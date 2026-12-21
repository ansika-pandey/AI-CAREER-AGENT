"""nav.py - page names, the 'Next step' buttons and the mobile-friendly styling."""
import streamlit as st

P_PROFILE = "👤 Profile"
P_EXPLORE = "🧭 Exams & Paths"
P_CAREERS = "🎯 Career Options"
P_COLLEGES = "🏫 Colleges & Cutoffs"
P_GAPS = "📊 Skill Gaps"
P_QUIZ = "🧪 Skill Quiz"
P_ROADMAP = "🗺️ Roadmap"
P_PROJECTS = "🛠️ Projects"
P_PROGRESS = "📈 Progress"
P_JOBS = "💼 Jobs & Internships"
P_INTERVIEW = "🎤 Interview Prep"
P_COACH = "💬 AI Coach"
P_FEEDBACK = "📝 Feedback"
P_ADMIN = "🔒 Admin"

FLOW = [P_PROFILE, P_EXPLORE, P_CAREERS, P_GAPS, P_QUIZ, P_ROADMAP, P_PROJECTS,
        P_PROGRESS, P_JOBS, P_INTERVIEW, P_COACH]

CSS = """
<style>
/* "Press Ctrl+Enter to apply" hints confuse people on phones, so hide them */
[data-testid="InputInstructions"] { display: none !important; }
#MainMenu, footer { visibility: hidden; }
.block-container { padding-top: 1.2rem; padding-bottom: 4rem; max-width: 900px; }
@media (max-width: 640px) {
  .stButton > button, .stDownloadButton > button, [data-testid="stLinkButton"] a { width: 100%; }
  .block-container { padding-left: 0.8rem; padding-right: 0.8rem; }
}
.cc-badge { display:inline-block; padding:2px 8px; border-radius:10px; font-size:0.75rem; margin-right:6px; }
.cc-official { background:#d1f2dc; color:#0a5a25; }
.cc-unofficial { background:#fdebc8; color:#7a4a00; }
</style>
"""


def inject_css():
    st.markdown(CSS, unsafe_allow_html=True)


def go(page):
    """Button callback: runs BEFORE the page reruns, so it may change the menu choice."""
    st.session_state["page"] = page


def next_of(page):
    if page in FLOW:
        i = FLOW.index(page)
        if i + 1 < len(FLOW):
            return FLOW[i + 1]
    return None


def next_button(current, label=None, target=None):
    """Big 'Next step' button shown at the bottom of a page."""
    target = target or next_of(current)
    if not target:
        return
    st.divider()
    st.button(label or f"Next step: {target} →", type="primary", on_click=go, args=(target,),
              key=f"next_{current}_{target}")


def step_text(page):
    if page in FLOW:
        return f"Step {FLOW.index(page) + 1} of {len(FLOW)}"
    return ""


def badge(official):
    cls, text = ("cc-official", "Official source") if official else ("cc-unofficial", "Unofficial - confirm on the official site")
    return f'<span class="cc-badge {cls}">{text}</span>'
