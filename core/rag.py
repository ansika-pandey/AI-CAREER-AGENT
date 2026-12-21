"""
rag.py - "retrieve, then answer": live search results are given to the AI as numbered
sources and the AI may answer ONLY from them.

Safety rules built in:
  * links shown to the student always come from the search results, never from the AI
  * every card says whether the source is official and when it was fetched
  * if nothing is found we say so and show official portals instead of guessing
"""
import time

import streamlit as st

from core import kb, retrieval, storage
from core.ai import pick_list, safe
from core.state import lang_rule, profile_text

SESSION_LIMIT = 15          # live searches per student per hour (protects the free search credits)


def available():
    return retrieval.configured()


def _allowed():
    now = time.time()
    calls = [t for t in st.session_state.get("_live_calls", []) if now - t < 3600]
    st.session_state["_live_calls"] = calls
    return len(calls) < SESSION_LIMIT


def live_search(query, domains, time_range=None, topic="general", max_results=6, depth="basic"):
    """One live search with a per-session limit. Returns the retrieval result dict."""
    if not retrieval.configured():
        return {"ok": False, "error": "Live search is not switched on for this app yet.", "results": [],
                "as_of": retrieval.now_text(), "cached": False}
    if not _allowed():
        return {"ok": False, "error": "You have used many live searches this hour. Please try again later.",
                "results": [], "as_of": retrieval.now_text(), "cached": False}
    with st.spinner("Checking the latest information on official websites..."):
        res = retrieval.search(query, domains, time_range, topic, max_results, depth)
    if res.get("ok") and not res.get("cached"):
        st.session_state.setdefault("_live_calls", []).append(time.time())
        storage.bump_stat("live_searches")
    return res


def sources_text(results, limit=900):
    lines = []
    for i, r in enumerate(results, 1):
        date = f", date {r['date']}" if r.get("date") else ""
        lines.append(f"[{i}] {r['title']} ({retrieval.domain_of(r['url'])}{date})\n{r['content'][:limit]}")
    return "\n\n".join(lines)


def src_index(item, results):
    try:
        n = int(item.get("source"))
    except Exception:
        return None
    return n - 1 if 1 <= n <= len(results) else None


def show_sources(results, official_domains, title="Sources"):
    """Renders the source list with official/unofficial badges. Links come only from results."""
    from core import nav
    if not results:
        return
    st.markdown(f"**{title}**")
    for r in results:
        off = retrieval.is_official(r["url"], official_domains)
        st.markdown(nav.badge(off) + f"[{r['title']}]({r['url']})", unsafe_allow_html=True)


def show_fetch_info(res):
    note = " (saved result, under 6 hours old)" if res.get("cached") else ""
    st.caption(f"Fetched: {res.get('as_of', '')}{note}. Always confirm on the official website before you apply or pay.")


# ------------------------------------------------------------------ tasks
def exam_update(exam):
    """Latest notification news for one exam or scheme."""
    year = retrieval.now_ist().year
    query = f"{exam['name']} {year} notification official dates eligibility"
    res = live_search(query, kb.domains("official"), time_range="year", max_results=5)
    out = {"res": res, "data": None}
    if res.get("ok") and res["results"]:
        prompt = (
            "From the numbered SOURCES only, give the latest update about this exam or scheme for a student. "
            "Include a date ONLY if it appears in a source. If the sources do not say, write nothing for that field.\n"
            f"{lang_rule()}\nExam: {exam['name']}\nToday: {retrieval.now_text()}\n"
            f"SOURCES:\n{sources_text(res['results'])}\n"
            'Return ONLY JSON: {"summary":"2 short sentences","dates":[{"event":"","date":"","source":1}]}')
        out["data"] = safe(prompt, msg="Reading the latest notices...")
    return out


def find_jobs(kind, role, place):
    """Live job / internship / apprenticeship search. Returns {res, items}."""
    year = retrieval.now_ist().year
    official = kb.domains("official")
    if kind == "Government jobs":
        query, domains = f"{role} recruitment notification {year} apply online last date", official
    elif kind == "Internships":
        query, domains = f"{role} internship {year} apply {place}", official + kb.domains("jobs_extra")
    elif kind == "Apprenticeships & training":
        query, domains = f"{role} apprenticeship training {year} apply {place}", official
    else:
        query, domains = f"{role} jobs for freshers {place} {year}", official + kb.domains("jobs_extra")
    res = live_search(query, domains, time_range="month", max_results=8)
    if res.get("ok") and not res["results"]:
        res = live_search(query, domains, time_range="year", max_results=8)
    out = {"res": res, "items": []}
    if res.get("ok") and res["results"]:
        prompt = (
            "From the numbered SOURCES only, list real openings or notices. Copy details exactly. "
            "If a detail (last date, place, how to apply) is not in the source write 'see source'. "
            "Skip anything that is not a real opening or notice. Do not invent anything.\n"
            f"{lang_rule()}\nLooking for: {kind}, role: {role}, place: {place}\nToday: {retrieval.now_text()}\n"
            f"SOURCES:\n{sources_text(res['results'])}\n"
            'Return ONLY JSON: {"items":[{"title":"","organisation":"","location":"","last_date":"","how_to_apply":"","source":1}]}')
        data = safe(prompt, msg="Reading the latest openings...")
        out["items"] = [i for i in pick_list(data, "items") if isinstance(i, dict) and src_index(i, res["results"]) is not None]
    return out


def find_cutoffs(exam_label, course, colleges, category, home_state):
    year = retrieval.now_ist().year
    domains = kb.domains("official") + kb.domains("cutoff_extra")
    place = colleges.strip() or course
    query = f"{exam_label} {year - 1} {year} cutoff closing rank {place} {course} {category} {home_state}"
    res = live_search(query, domains, time_range="year", max_results=8, depth="advanced")
    out = {"res": res, "rows": [], "note": ""}
    if res.get("ok") and res["results"]:
        prompt = (
            "From the numbered SOURCES only, extract admission cutoffs (closing rank or marks) for the student's request. "
            "Copy numbers exactly as written; include the year, round and quota/category if the source says so. "
            "If a number is not in the sources, do NOT guess - leave it out. If nothing matches, return an empty list.\n"
            f"{lang_rule()}\nRequest: exam {exam_label}, course {course}, colleges {colleges or 'any'}, "
            f"category {category}, home state {home_state}\n"
            f"SOURCES:\n{sources_text(res['results'], 1200)}\n"
            'Return ONLY JSON: {"rows":[{"college":"","course":"","category":"","year":"","round":"","cutoff":"","source":1}],'
            '"note":"one sentence on what the numbers mean or what is missing"}')
        data = safe(prompt, msg="Reading cutoff tables...")
        if isinstance(data, dict):
            out["rows"] = [r for r in pick_list(data, "rows") if isinstance(r, dict) and src_index(r, res["results"]) is not None]
            out["note"] = str(data.get("note", ""))
    return out


def course_links(skill):
    """Current free course pages for a skill (links only, no AI)."""
    domains = ["swayam.gov.in", "nptel.ac.in", "skillindiadigital.gov.in", "diksha.gov.in", "ncs.gov.in"]
    return live_search(f"free course {skill} certificate", domains, time_range=None, max_results=5)


def coach_sources(question):
    """Live sources for a time-sensitive coaching question."""
    return live_search(f"{question} India official", kb.domains("official"), time_range="year", max_results=5)
