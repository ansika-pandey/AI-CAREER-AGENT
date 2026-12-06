"""jobmatch.py - paste a real job description and see how well you match."""
import pandas as pd
import streamlit as st

from core.ai import safe
from core.prompts import jd_prompt
from core.state import need, reset_plan


def render():
    st.header("🎯 Job match")
    if not need("profile"):
        return
    st.write("Paste a real job posting. The AI compares it with your profile and shows what to learn.")
    text = st.text_area("Job description", height=220, key="jd_text")
    if st.button("Analyse job match", type="primary"):
        if len(text.strip()) < 60:
            st.warning("Please paste the full job description.")
        else:
            data = safe(jd_prompt(text), msg="Comparing you with this job...")
            if data:
                st.session_state.jd_result = data

    r = st.session_state.jd_result
    if not r:
        return
    st.subheader(r.get("role_title") or "This job")
    try:
        match = max(0, min(100, int(float(r.get("match_percent", 0)))))
    except Exception:
        match = 0
    st.progress(match / 100, text=f"{match}% match")
    st.write(r.get("summary", ""))
    gaps = [g for g in (r.get("gaps") or []) if isinstance(g, dict) and "skill" in g]
    if gaps:
        df = pd.DataFrame(gaps)
        if {"current", "required"} <= set(df.columns):
            st.bar_chart(df.set_index("skill")[["current", "required"]])
        for g in gaps:
            st.write(f"- **{g['skill']}**: you {g.get('current', 0)}/{g.get('required', 0)} - {g.get('reason', '')}")
    tips = r.get("resume_tips") or []
    if tips:
        st.subheader("📝 Resume tips for this job")
        for t in tips:
            st.write("- " + str(t))
    if gaps and st.button("Use this job as my target and build a plan"):
        st.session_state.target = r.get("role_title") or "Target role"
        reset_plan()
        st.session_state.gaps = {"summary": r.get("summary", ""), "gaps": [
            {"skill": str(g["skill"]), "current": int(float(g.get("current", 0))),
             "required": int(float(g.get("required", 0))), "reason": str(g.get("reason", ""))}
            for g in gaps]}
        st.success("Done! Open Roadmap to generate your plan for this job.")
