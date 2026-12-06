"""profile.py - onboarding form, plus optional resume import."""
import streamlit as st

from core.ai import safe
from core.prompts import COMPANY_TYPES, SKILLS, resume_prompt

YEARS = ["1st", "2nd", "3rd", "4th"]


def _seed(key, value):
    """Give a widget its starting value (only if it does not have one yet)."""
    if key not in st.session_state:
        st.session_state[key] = value


def _apply_resume(d):
    """Copy the AI's reading of the resume into the form fields."""
    if d.get("education"):
        st.session_state["p_edu"] = str(d["education"])
    if d.get("year") in YEARS:
        st.session_state["p_year"] = d["year"]
    interests = d.get("interests")
    if isinstance(interests, list):
        interests = ", ".join(str(i) for i in interests)
    if interests:
        st.session_state["p_interests"] = str(interests)
    if d.get("goal"):
        st.session_state["p_goal"] = str(d["goal"])
    found = {}
    for item in d.get("skills") or []:
        if not isinstance(item, dict):
            continue
        match = next((s for s in SKILLS if s.lower() == str(item.get("skill", "")).lower()), None)
        if match:
            try:
                level = max(1, min(5, int(float(item.get("level", 2)))))
            except Exception:
                level = 2
            found[match] = level
    if found:
        st.session_state["p_skills"] = list(found)
        for s, lvl in found.items():
            st.session_state[f"sk_{s}"] = lvl


def render():
    st.header("👤 Tell us about yourself")
    prof = st.session_state.profile or {}

    # --- resume import (runs BEFORE the form widgets are created) ---
    with st.expander("📄 Fill this form automatically from your resume (optional)"):
        text = st.text_area("Paste your resume text here", height=160, key="resume_text")
        if st.button("Auto-fill my profile"):
            if len(text.strip()) < 40:
                st.warning("Please paste more of your resume first.")
            else:
                data = safe(resume_prompt(text), msg="Reading your resume...")
                if data:
                    _apply_resume(data)
                    st.rerun()

    # --- starting values (from the saved profile) ---
    _seed("p_name", prof.get("name", ""))
    _seed("p_edu", prof.get("education", "B.Tech Computer Science"))
    _seed("p_year", prof.get("year") if prof.get("year") in YEARS else "4th")
    _seed("p_interests", prof.get("interests", "Artificial Intelligence, Problem Solving"))
    _seed("p_skills", [s for s in prof.get("skills", {}) if s in SKILLS])
    _seed("p_goal", prof.get("goal", "Not sure"))
    _seed("p_company", prof.get("company") if prof.get("company") in COMPANY_TYPES else "Any")
    for s, lvl in prof.get("skills", {}).items():
        _seed(f"sk_{s}", lvl)

    name = st.text_input("Name", key="p_name")
    education = st.text_input("Education", key="p_edu")
    year = st.selectbox("Year", YEARS, key="p_year")
    interests = st.text_area("Interests", key="p_interests")
    chosen = st.multiselect("Skills you already have", SKILLS, key="p_skills")
    skills = {}
    if chosen:
        st.write("Rate yourself honestly (1 = beginner, 5 = expert):")
        for s in chosen:
            _seed(f"sk_{s}", 2)
            skills[s] = st.slider(s, 1, 5, key=f"sk_{s}")
    goal = st.text_input("Career goal (type 'Not sure' if undecided)", key="p_goal")
    company = st.selectbox("Which kind of company do you want to join?", COMPANY_TYPES, key="p_company")
    st.caption("This changes the career advice, roadmap, projects and interview questions.")

    if st.button("Save profile", type="primary"):
        if not name.strip():
            st.error("Please enter your name.")
        else:
            st.session_state.profile = {
                "name": name, "education": education, "year": year, "interests": interests,
                "skills": skills, "goal": goal, "company": company}
            st.success("Profile saved! Go to Career Paths.")
