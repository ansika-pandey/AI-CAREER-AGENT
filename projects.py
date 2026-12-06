"""projects.py - portfolio project ideas."""
import streamlit as st

from core.ai import safe
from core.prompts import projects_prompt
from core.state import need


def render():
    st.header("🛠️ Project recommendations")
    if not need("profile", "target"):
        return
    label = "Regenerate projects" if st.session_state.projects else "Suggest projects"
    if st.button(label, type="primary"):
        data = safe(projects_prompt())
        if data:
            st.session_state.projects = data["projects"]
    for p in st.session_state.projects or []:
        with st.expander(f"{p['title']}  ({p['level']})", expanded=True):
            st.write(p["description"])
            st.write("**Skills:** " + ", ".join(p["skills_used"]))
            for n, s in enumerate(p["steps"], 1):
                st.write(f"{n}. {s}")
            st.success("Portfolio tip: " + p["portfolio_tip"])
