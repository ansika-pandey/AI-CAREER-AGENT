"""jobs.py - live jobs, internships and apprenticeships from official and trusted sources."""
import streamlit as st

from core import kb, nav, rag, retrieval
from core.state import main_id

KINDS = ["Government jobs", "Private jobs", "Internships", "Apprenticeships & training"]
PORTALS = [("National Career Service", "https://www.ncs.gov.in"),
           ("PM Internship", "https://pminternship.mca.gov.in"),
           ("Apprenticeship India", "https://www.apprenticeshipindia.gov.in"),
           ("Employment News", "https://www.employmentnews.gov.in")]


def render():
    st.caption(nav.step_text(nav.P_JOBS))
    st.header("💼 Latest jobs and internships")
    prof = st.session_state.profile
    if not prof:
        st.warning("Please complete **your Profile** first.")
        st.button(f"Go to {nav.P_PROFILE}", on_click=nav.go, args=(nav.P_PROFILE,), key="jobs_need_profile")
        return
    career = kb.career(main_id()) if main_id() else None
    st.write("We search official job portals and trusted sites right now, so you do not depend on old posts or forwarded messages.")
    if not rag.available():
        st.info("Live search is switched off in this demo. Use the official portals below.")
    with st.form("jobs_form"):
        kind = st.selectbox("What are you looking for?", KINDS)
        role = st.text_input("Job or field", value=career["title"] if career else "")
        place = st.text_input("Place (state or district)", value=prof.get("state", "") or "India")
        go = st.form_submit_button("Find the latest openings", type="primary")
    if go:
        st.session_state["_jobs_out"] = rag.find_jobs(kind, role.strip() or "entry level", place.strip() or "India")

    out = st.session_state.get("_jobs_out")
    if out:
        res = out["res"]
        official = kb.domains("official")
        if not res.get("ok"):
            st.warning(res.get("error", "Search failed."))
        elif not out["items"]:
            st.info("We could not find clear openings in the pages we read. Check the sources below and the official portals.")
        for item in out["items"]:
            i = rag.src_index(item, res["results"])
            src = res["results"][i]
            with st.container(border=True):
                st.markdown(f"**{item.get('title', 'Opening')}**")
                st.caption(f"{item.get('organisation', '')} · {item.get('location', '')}")
                st.write(f"**Last date:** {item.get('last_date', 'see source')}")
                st.write(f"**How to apply:** {item.get('how_to_apply', 'see source')}")
                st.markdown(rag_badge(src["url"], official) + f"[Open source]({src['url']})", unsafe_allow_html=True)
        if res.get("ok"):
            rag.show_sources(res["results"], official, "All pages we read")
            rag.show_fetch_info(res)
    st.markdown("**Official portals (check these too)**")
    cols = st.columns(2)
    for n, (label, url) in enumerate(PORTALS):
        cols[n % 2].link_button(label, url)
    st.caption("Never pay money to get a job. Real government and company jobs do not ask for fees for selection.")
    nav.next_button(nav.P_JOBS)


def rag_badge(url, official):
    return nav.badge(retrieval.is_official(url, official))
