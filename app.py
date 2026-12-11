"""
app.py - the entry point. It only does four things:
  1. open a public share link if the URL has ?share=...
  2. check the API key and log the student in
  3. show the sidebar menu and run the chosen page
  4. auto-save the student's progress
All the real work lives in core/ (logic) and views/ (one file per page).
"""
from dotenv import load_dotenv

load_dotenv(override=True)      # reads .env on your laptop (does nothing on the cloud)

import streamlit as st

st.set_page_config(page_title="CareerCompass AI", page_icon="🧭", layout="wide")

from core import ai, state
from views import (account, admin, careers, coach, feedback, gaps, interview, jobmatch, login,
                   profile, progress, projects, quiz, roadmap, shared)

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

# 3. Sidebar menu and page
PAGES = {
    "👤 Profile": profile.render,
    "🔍 Career Paths": careers.render,
    "🎯 Job Match": jobmatch.render,
    "📊 Skill Gaps": gaps.render,
    "🧪 Skill Quiz": quiz.render,
    "🗺️ Roadmap": roadmap.render,
    "🛠️ Projects": projects.render,
    "📈 Progress": progress.render,
    "🎤 Interview Prep": interview.render,
    "💬 AI Coach": coach.render,
    "📝 Feedback": feedback.render,
}
if admin.is_admin():                       # the menu item exists only for the owner
    PAGES["🔒 Admin"] = admin.render


def default_page():
    """Where a returning student should land."""
    s = st.session_state
    if not s.profile:
        return "👤 Profile"
    if not s.target:
        return "🔍 Career Paths"
    if not s.gaps:
        return "📊 Skill Gaps"
    if not s.roadmap:
        return "🗺️ Roadmap"
    return "📈 Progress"


if "page" not in st.session_state or st.session_state["page"] not in PAGES:
    st.session_state["page"] = default_page()

st.sidebar.title("🧭 CareerCompass AI")
login.sidebar_status()
account.recovery_box()
st.sidebar.caption("Last AI call: " + st.session_state.get("last_call", "none yet"))
page = st.sidebar.radio("Go to", list(PAGES), key="page")
if st.session_state.profile:
    st.sidebar.success(f"Hi {st.session_state.profile['name']}!")
if st.session_state.target:
    st.sidebar.info(f"Target: {st.session_state.target}")

try:
    PAGES[page]()
except Exception as e:
    st.error(f"Something went wrong on this page: {type(e).__name__}: {e}")
    with st.expander("Technical details"):
        st.exception(e)

# 4. Save everything that changed
state.autosave()
