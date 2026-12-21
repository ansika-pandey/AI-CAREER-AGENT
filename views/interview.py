"""interview.py - practice questions for the next stage (interview, viva, trade test) with a 0-10 score."""
import pandas as pd
import streamlit as st

from core import kb, nav
from core.ai import pick_list, safe
from core.prompts import feedback_prompt, questions_prompt
from core.state import need, plan_selector


def render():
    st.caption(nav.step_text(nav.P_INTERVIEW))
    st.header("🎤 Interview practice")
    if not need("profile", "main"):
        return
    cid = plan_selector("interview")
    career = kb.career(cid)
    summary = st.container()
    questions = st.session_state.questions.get(cid)

    if st.button("New questions" if questions else "Get practice questions", type="primary"):
        data = safe(questions_prompt(career))
        items = [q for q in pick_list(data, "questions") if isinstance(q, dict) and q.get("q")] if data else []
        if items:
            st.session_state.questions[cid] = items
            st.rerun()
    for n, item in enumerate(st.session_state.questions.get(cid) or []):
        st.write(f"**Q{n + 1}. {item['q']}**")
        st.caption("Hint: " + str(item.get("hint", "")))
        with st.form(f"ans_form_{cid}_{n}"):
            ans = st.text_area("Your answer", key=f"ans_{cid}_{n}")
            sent = st.form_submit_button("Get score and feedback")
        if sent and ans.strip():
            data = safe(feedback_prompt(item["q"], ans), msg="Checking your answer...")
            if isinstance(data, dict):
                try:
                    score = max(0, min(10, int(float(data.get("score", 0)))))
                except Exception:
                    score = 0
                st.session_state.interview_fb[item["q"]] = {
                    "score": score, "strengths": str(data.get("strengths", "")),
                    "improve": str(data.get("improve", "")), "better_answer": str(data.get("better_answer", ""))}
                st.session_state.interview_scores.append({"q": item["q"], "score": score})
        fb = st.session_state.interview_fb.get(item["q"])
        if fb:
            st.metric("Score", f"{fb['score']}/10")
            st.write("**What was good:** " + fb["strengths"])
            st.write("**To improve:** " + fb["improve"])
            st.info("A better answer: " + fb["better_answer"])

    scores = st.session_state.interview_scores
    with summary:
        if scores:
            avg = sum(s["score"] for s in scores) / len(scores)
            c1, c2 = st.columns(2)
            c1.metric("Answers scored", len(scores))
            c2.metric("Average score", f"{avg:.1f}/10")
            if len(scores) > 1:
                st.line_chart(pd.DataFrame({"score": [s["score"] for s in scores]}))
    nav.next_button(nav.P_INTERVIEW)
