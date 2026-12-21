"""colleges.py - college cutoffs fetched live from counselling and college sources."""
import streamlit as st

from core import kb, nav, rag
from core.state import need

EXAMS = ["JEE Main / JoSAA (NITs, IIITs, IITs)", "NEET UG counselling (MBBS, BDS, others)",
         "CUET UG (central universities)", "MHT-CET (Maharashtra)", "Other state CET or exam"]
CATEGORIES = ["General", "EWS", "OBC-NCL", "SC", "ST", "PwD"]


def render():
    st.header("🏫 College cutoffs")
    if not need("profile"):
        return
    prof = st.session_state.profile
    st.write("Find recent opening and closing ranks or marks for the colleges you want. "
             "We read them from counselling and college websites right now. We never guess a number.")
    if not rag.available():
        st.info("Live search is switched off in this demo. Use the official counselling websites below.")
    with st.form("cutoff_form"):
        exam_label = st.selectbox("Exam", EXAMS)
        other = st.text_input("If 'Other', write the exam name (optional)")
        course = st.text_input("Course or branch", placeholder="e.g. Computer Science, MBBS, B.Sc Agriculture")
        colleges = st.text_input("College names (optional, separate with commas)")
        c1, c2 = st.columns(2)
        category = c1.selectbox("Your category", CATEGORIES)
        home = c2.text_input("Home state", value=prof.get("state", ""))
        go = st.form_submit_button("Find cutoffs", type="primary")
    if go:
        if len(course.strip()) < 2:
            st.warning("Please enter a course or branch.")
        else:
            label = other.strip() if exam_label.startswith("Other") and other.strip() else exam_label
            st.session_state["_cutoff_out"] = rag.find_cutoffs(label, course.strip(), colleges, category, home)

    out = st.session_state.get("_cutoff_out")
    if out:
        res = out["res"]
        if not res.get("ok"):
            st.warning(res.get("error", "Search failed."))
        elif not out["rows"]:
            st.info("We could not find clear cutoff numbers in the pages we read. Open the sources or the official portals below.")
        else:
            st.subheader("Cutoffs found")
            for r in out["rows"]:
                i = rag.src_index(r, res["results"])
                link = f" [source]({res['results'][i]['url']})" if i is not None else ""
                st.markdown(f"- **{r.get('college') or 'College'}** · {r.get('course', '')} · {r.get('category', '')} · "
                            f"{r.get('year', '')} {r.get('round', '')}: **{r.get('cutoff', 'see source')}**{link}")
            if out.get("note"):
                st.caption(out["note"])
        if res.get("ok"):
            rag.show_sources(res["results"], kb.domains("official"), "Pages we read")
            rag.show_fetch_info(res)
    st.markdown("**Official counselling websites**")
    c1, c2, c3 = st.columns(3)
    c1.link_button("JoSAA", "https://josaa.nic.in")
    c2.link_button("NEET / MCC", "https://mcc.nic.in")
    c3.link_button("CUET", "https://cuet.nta.nic.in")
    st.caption("Cutoffs change every year and every round. They also differ by quota, home state and category.")
