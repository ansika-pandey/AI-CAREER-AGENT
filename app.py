"""
app.py - the entry point. It only does four things:
  1. open a public share link if the URL has ?share=...
  2. check the API key and log the student in
  3. show the menu and run the chosen page
  4. save the student's progress in the background
All the real work lives in core/ (logic) and views/ (one file per page).
"""
from dotenv import load_dotenv

load_dotenv(override=True)      # reads .env on your laptop (does nothing on the cloud)

import streamlit as st

st.set_page_config(page_title="CareerCompass AI", page_icon="🧭", layout="centered")

from core import ai, nav, state
from views import (account, admin, careers, coach, colleges, explore, feedback, gaps, interview, jobs,
                   login, profile, progress, projects, quiz, roadmap, shared)

nav.inject_css()

# 1. Public read-only roadmap page (no login needed)
if "share" in st.query_params:
    shared.render(st.query_params["share"])
    st.stop()

# 2. Setup checks and login
if not ai.init_ai():
    st.error("GROQ_API_KEY not found. Add it to .env (local) or to the app Secrets (Streamlit Cloud).")
    st.stop()
state.init_state()
if not login.gate():
    st.stop()

# 3. Menu and page
PAGES = {
    nav.P_PROFILE: profile.render,
    nav.P_EXPLORE: explore.render,
    nav.P_CAREERS: careers.render,
    nav.P_COLLEGES: colleges.render,
    nav.P_GAPS: gaps.render,
    nav.P_QUIZ: quiz.render,
    nav.P_ROADMAP: roadmap.render,
    nav.P_PROJECTS: projects.render,
    nav.P_PROGRESS: progress.render,
    nav.P_JOBS: jobs.render,
    nav.P_INTERVIEW: interview.render,
    nav.P_COACH: coach.render,
    nav.P_FEEDBACK: feedback.render,
}
if admin.is_admin():                       # the menu item exists only for the owner
    PAGES[nav.P_ADMIN] = admin.render


def default_page():
    """Where a returning student should land."""
    s = st.session_state
    if not s.profile:
        return nav.P_PROFILE
    if not state.main_id():
        return nav.P_EXPLORE
    cid = state.active_id()
    if not s.gaps.get(cid):
        return nav.P_GAPS
    if not s.roadmaps.get(cid):
        return nav.P_ROADMAP
    return nav.P_PROGRESS


if "page" not in st.session_state or st.session_state["page"] not in PAGES:
    st.session_state["page"] = default_page()

st.sidebar.title("🧭 CareerCompass AI")
login.sidebar_status()
account.recovery_box()
page = st.sidebar.radio("Go to", list(PAGES), key="page")
if st.session_state.profile:
    st.sidebar.success(f"Hi {st.session_state.profile['name']}!")
if state.main_id():
    from core import kb
    st.sidebar.info(f"Main goal: {kb.career(state.main_id())['title']}")
st.sidebar.caption("Last AI call: " + st.session_state.get("last_call", "none yet"))

try:
    PAGES[page]()
except Exception as e:
    st.error(f"Something went wrong on this page: {type(e).__name__}: {e}")
    with st.expander("Technical details"):
        st.exception(e)

# 4. Save everything that changed (in the background, so the page never waits)
state.autosave()
