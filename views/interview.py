"""interview.py - interview questions with a 0-10 score and feedback per answer."""
import pandas as pd
import streamlit as st

from core.ai import pick_list, safe
from core.prompts import feedback_prompt, questions_prompt
from core.state import need


def render():
    st.header("🎤 Interview preparation")
    if not need("profile", "target"):
        return
    summary = st.container()          # filled at the end so it shows the latest scores

    label = "Regenerate questions" if st.session_state.questions else "Generate interview questions"
    if st.button(label, type="primary"):
        data = safe(questions_prompt())
        if data:
            st.session_state.questions = pick_list(data, "questions")

    for n, item in enumerate(st.session_state.questions or []):
        st.write(f"**Q{n + 1}. {item['q']}**")
        st.caption("Hint: " + item["hint"])
        ans = st.text_area("Your answer", key=f"ans_{n}")
        if st.button("Get score & feedback", key=f"fb_{n}") and ans.strip():
            data = safe(feedback_prompt(item["q"], ans), msg="Evaluating your answer...")
            if data:
                try:
                    score = max(0, min(10, int(float(data.get("score", 0)))))
                except Exception:
                    score = 0
                st.session_state.interview_fb[item["q"]] = {
                    "score": score, "strengths": str(data.get("strengths", "")),
                    "improve": str(data.get("improve", "")),
                    "better_answer": str(data.get("better_answer", ""))}
                st.session_state.interview_scores.append({"q": item["q"], "score": score})
        fb = st.session_state.interview_fb.get(item["q"])
        if fb:
            st.metric("Score", f"{fb['score']}/10")
            st.write("**What was good:** " + fb["strengths"])
            st.write("**To improve:** " + fb["improve"])
            st.info("Better answer: " + fb["better_answer"])

    scores = st.session_state.interview_scores
    with summary:
        if scores:
            avg = sum(s["score"] for s in scores) / len(scores)
            c1, c2 = st.columns(2)
            c1.metric("Answers scored", len(scores))
            c2.metric("Average score", f"{avg:.1f}/10")
            if len(scores) > 1:
                st.line_chart(pd.DataFrame({"score": [s["score"] for s in scores]}))
