"""explore.py - exams, entrance tests and schemes that fit the student, with a live 'latest notification' check."""
import streamlit as st

from core import kb, nav, rag, retrieval
from core.ai import pick_list
from core.state import need

TABS = [("🎓 Study & entrance exams", ("entrance",)),
        ("🏛️ Government & defence jobs", ("govt", "defence")),
        ("🛠️ Skills & self-employment", ("scheme",))]


def _show_update(e, out):
    res = out["res"]
    if not res.get("ok"):
        st.warning(res.get("error", "Live search is not available."))
        if e.get("url"):
            st.link_button("Open the official website", e["url"])
        return
    if not res["results"]:
        st.info("No recent official notice was found. Please check the official website.")
        return
    data = out.get("data")
    if isinstance(data, dict) and data.get("summary"):
        st.write(data["summary"])
    if isinstance(data, dict):
        for d in pick_list(data, "dates"):
            if isinstance(d, dict) and d.get("date") and d.get("event"):
                i = rag.src_index(d, res["results"])
                link = f" - [source]({res['results'][i]['url']})" if i is not None else ""
                st.write(f"📅 **{d['event']}**: {d['date']}{link}")
    rag.show_sources(res["results"], kb.domains("official"), "Where this comes from")
    rag.show_fetch_info(res)


def _card(e, tab):
    results = st.session_state.setdefault("_exam_res", {})
    opened = st.session_state.get("_open_exam") == e["id"]
    with st.expander(("✅ " if e["now"] else "⏳ ") + e["name"], expanded=opened):
        st.write(e["what"])
        st.write("**Who can apply:** " + e["eligibility"])
        st.caption(f"Run by: {e['body']}")
        if not e["now"]:
            st.info("You can apply for this after you complete more studies.")
        c1, c2 = st.columns(2)
        if e.get("url"):
            c1.link_button("🌐 Official website", e["url"])
        if rag.available():
            if c2.button("🔄 Latest notification", key=f"upd_{tab}_{e['id']}"):
                st.session_state["_open_exam"] = e["id"]
                results[e["id"]] = rag.exam_update(e)
                opened = True
        if e["id"] in results:
            _show_update(e, results[e["id"]])


def render():
    st.caption(nav.step_text(nav.P_EXPLORE))
    st.header("🧭 Exams and paths for you")
    if not need("profile"):
        return
    prof = st.session_state.profile
    st.write(f"Based on your education: **{prof.get('stage', '')}**"
             + (f" ({prof['stream_label']})" if prof.get("stream_label") else ""))
    st.caption(f"Our guide was reviewed in {kb.meta()['reviewed']}. Dates, vacancies and cutoffs change, so tap "
               "**Latest notification** to check official websites right now.")
    if not rag.available():
        st.info("Live updates are switched off in this demo. Official links are still shown on every card.")
    c1, c2 = st.columns(2)
    later = c1.checkbox("Also show exams for after I study more", value=False)
    only = c2.checkbox("Only things that match my interests", value=False)

    tabs = st.tabs([t for t, _ in TABS])
    for tab, (label, kinds) in zip(tabs, TABS):
        with tab:
            items = kb.exams_for(prof, kinds, include_later=later, only_interests=only)
            if not items:
                st.info("Nothing matched. Try turning off 'Only things that match my interests'.")
            for e in items:
                _card(e, kinds[0])
    st.caption("✅ = you can apply now   ⏳ = later")
    nav.next_button(nav.P_EXPLORE, label="Next step: Choose your career options →")
