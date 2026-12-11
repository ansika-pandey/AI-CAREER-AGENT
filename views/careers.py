"""careers.py - AI career recommendations and choosing a target role."""
import streamlit as st

from core.ai import pick_list, safe
from core.prompts import careers_prompt
from core.state import need, reset_plan


def render():
    st.header("🔍 Discover career paths")
    if not need("profile"):
        return
    if st.button("Recommend careers for me", type="primary"):
        data = safe(careers_prompt())
        if data:
            st.session_state.careers = pick_list(data, "careers")
    careers = st.session_state.careers
    if careers:
        for c in careers:
            st.subheader(c["role"])
            st.progress(min(int(c["match_percent"]), 100) / 100, text=f"{c['match_percent']}% match")
            st.write(c["why"])
            st.write("**Skills to build:** " + ", ".join(c["recommended_skills"]))
            st.info("Next step: " + c["next_step"])
        pick = st.selectbox("Choose your target role", [c["role"] for c in careers])
        custom = st.text_input("...or type any other role (optional)")
        if st.button("Set as my target"):
            st.session_state.target = custom.strip() or pick
            reset_plan()
            st.success(f"Target set: {st.session_state.target}. Now open Skill Gaps.")
