"""coach.py - AI coach. Time-sensitive questions are answered from live official sources."""
import streamlit as st

from core import kb, nav, rag, retrieval
from core.ai import safe
from core.prompts import coach_prompt, progress_feedback_prompt
from core.state import main_id, need

LIVE_WORDS = ("last date", "vacanc", "notification", "cutoff", "cut off", "cut-off", "result", "admit card", "apply",
              "registration", "latest", "new ", "2026", "2027", "2028", "salary", "fee", "date", "when", "syllabus",
              "age limit", "eligibility", "opening", "recruit", "admission", "exam pattern")


def needs_live(question):
    q = question.lower()
    return any(w in q for w in LIVE_WORDS)


def _career_text():
    c = kb.career(main_id()) if main_id() else None
    return f"Main career goal: {kb.career_brief(c)}\n" if c else ""


def _progress_stats():
    lines = []
    for cid, rm in st.session_state.roadmaps.items():
        c = kb.career(cid)
        done = sum(1 for v in st.session_state.done.get(cid, {}).values() if v)
        total = sum(len(p["tasks"]) for p in rm["phases"])
        lines.append(f"- {c['title'] if c else cid}: {done} of {total} tasks done in a {rm.get('weeks', '?')}-week plan")
    for k, v in st.session_state.quiz_results.items():
        lines.append(f"- Quiz {k}: {v['score']}/{v['total']}")
    scores = st.session_state.interview_scores
    if scores:
        lines.append(f"- Interview practice average: {sum(s['score'] for s in scores) / len(scores):.1f}/10")
    return "\n".join(lines) or "No activity yet."


def render():
    st.caption(nav.step_text(nav.P_COACH))
    st.header("💬 AI coach")
    if not need("profile"):
        return
    st.caption("Ask anything about studies, exams, jobs or money. For dates, vacancies, cutoffs or fees the coach "
               "reads live official sources and shows them.")
    if st.button("📋 Give me feedback on my progress"):
        st.session_state["_progress_fb"] = safe(progress_feedback_prompt(_progress_stats(), _career_text()),
                                                as_json=False, msg="Reviewing your progress...")
    if st.session_state.get("_progress_fb"):
        st.info(st.session_state["_progress_fb"])

    for m in st.session_state.chat:
        with st.chat_message(m["role"]):
            st.write(m["content"])
            for s in m.get("sources", []):
                st.markdown(f"[{s['title']}]({s['url']})")
    q = st.chat_input("Type your question...")
    if q:
        st.session_state.chat.append({"role": "user", "content": q})
        history = "\n".join(f"{m['role']}: {m['content']}" for m in st.session_state.chat[-8:])
        done = sum(1 for d in st.session_state.done.values() for v in d.values() if v)
        sources_text, shown = "", []
        if rag.available() and needs_live(q):
            res = rag.coach_sources(q)
            if res.get("ok") and res["results"]:
                sources_text = rag.sources_text(res["results"])
                shown = [{"title": r["title"], "url": r["url"]} for r in res["results"]]
        ans = safe(coach_prompt(history, done, sources_text, _career_text()), as_json=False)
        if ans:
            msg = {"role": "assistant", "content": ans}
            if shown:
                msg["sources"] = shown
                msg["content"] += f"\n\n_Fetched from official sources on {retrieval.now_text()}. Please confirm on the official website._"
            st.session_state.chat.append(msg)
        st.session_state.chat = st.session_state.chat[-30:]
        st.rerun()
    nav.next_button(nav.P_COACH, label="Share your feedback with us →", target=nav.P_FEEDBACK)
