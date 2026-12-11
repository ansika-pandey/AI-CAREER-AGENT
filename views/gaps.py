"""gaps.py - skill gap analysis. Also prepares projects and interview questions in parallel."""
import pandas as pd
import streamlit as st

from core.ai import pick_list, run_parallel
from core.prompts import gaps_prompt, projects_prompt, questions_prompt
from core.state import need


def render():
    st.header("📊 Skill gap analysis")
    if not need("profile", "target"):
        return
    if st.button("Analyse my gaps", type="primary"):
        res = run_parallel(
            {"gaps": (gaps_prompt(), True),
             "projects": (projects_prompt(), True),
             "questions": (questions_prompt(), True)},
            "Analysing gaps (projects and interview questions are prepared in the background)...")
        if res["gaps"] and isinstance(res["gaps"].get("gaps"), list):
            st.session_state.gaps = res["gaps"]
        elif res["gaps"]:
            st.error("The AI sent an unexpected answer. Please click again.")
        if res["projects"]:
            st.session_state.projects = pick_list(res["projects"], "projects")
        else:
            st.warning("Projects could not be prepared. Open Projects and click Suggest projects.")
        if res["questions"]:
            st.session_state.questions = pick_list(res["questions"], "questions")

    g = st.session_state.gaps
    if g:
        verified = {k.lower() for k in st.session_state.quiz_results}
        st.write(g.get("summary", ""))
        df = pd.DataFrame(g["gaps"])
        st.bar_chart(df.set_index("skill")[["current", "required"]])
        for row in g["gaps"]:
            gap = row["required"] - row["current"]
            icon = "🔴" if gap >= 3 else "🟠" if gap >= 1 else "🟢"
            badge = "  ✅ verified by quiz" if row["skill"].lower() in verified else ""
            st.write(f"{icon} **{row['skill']}**: level {row['current']}/{row['required']}{badge} - {row['reason']}")
        st.caption("Tip: take a Skill Quiz to verify your level. Verified levels update this chart.")
