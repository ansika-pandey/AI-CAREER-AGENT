"""quiz.py - verify a skill with an AI-written quiz and update the gap chart."""
import random

import pandas as pd
import streamlit as st

from core.ai import safe
from core.prompts import quiz_prompt
from core.state import need


def _self_rating(skill):
    prof = st.session_state.profile or {}
    for s, lvl in prof.get("skills", {}).items():
        if s.lower() == skill.lower():
            return lvl
    for row in (st.session_state.gaps or {}).get("gaps", []):
        if row["skill"].lower() == skill.lower() and not row.get("verified"):
            return row["current"]
    return 2


def _prepare(questions):
    """Shuffle options so the correct answer is not always in the same place."""
    prepared = []
    for q in questions:
        opts = [str(o) for o in q.get("options", [])][:4]
        try:
            correct = opts[int(q.get("answer_index", 0))]
        except Exception:
            continue
        random.shuffle(opts)
        prepared.append({"q": str(q.get("q", "")), "options": opts, "answer": opts.index(correct),
                         "explanation": str(q.get("explanation", ""))})
    return prepared


def render():
    st.header("🧪 Verified skill quiz")
    if not need("profile"):
        return
    gaps = (st.session_state.gaps or {}).get("gaps", [])
    options = [g["skill"] for g in gaps] or list((st.session_state.profile or {}).get("skills", {}))
    if not options:
        st.info("Add skills in Profile or run Skill Gaps first, then come back to test them.")
        return
    skill = st.selectbox("Skill to test", options)
    claimed = _self_rating(skill)
    st.caption(f"You currently rate yourself {claimed}/5 in {skill}.")

    if st.button("Generate quiz", type="primary"):
        data = safe(quiz_prompt(skill, claimed), msg="Writing your quiz...")
        if data:
            qs = _prepare(data.get("questions", []))
            if qs:
                st.session_state.quiz = {"skill": skill, "questions": qs, "self": claimed}
                st.session_state.quiz_review = None
                for i in range(10):
                    st.session_state.pop(f"quiz_{i}", None)
            else:
                st.error("The AI sent an unusable quiz. Please try again.")

    quiz = st.session_state.get("quiz")
    if quiz and quiz["skill"] == skill:
        for i, q in enumerate(quiz["questions"]):
            st.radio(f"Q{i + 1}. {q['q']}", q["options"], index=None, key=f"quiz_{i}")
        if st.button("Submit answers"):
            review, score = [], 0
            for i, q in enumerate(quiz["questions"]):
                picked = st.session_state.get(f"quiz_{i}")
                ok = picked == q["options"][q["answer"]]
                score += int(ok)
                review.append({"q": q["q"], "your": picked or "(no answer)",
                               "right": q["options"][q["answer"]], "ok": ok, "why": q["explanation"]})
            total = len(quiz["questions"])
            level = round(score / total * 5)
            st.session_state.quiz_review = {"skill": skill, "items": review, "score": score,
                                            "total": total, "level": level}
            st.session_state.quiz_results[skill] = {
                "score": score, "total": total, "level": level, "self_rating": quiz["self"]}
            for row in (st.session_state.gaps or {}).get("gaps", []):
                if row["skill"].lower() == skill.lower():
                    row["current"] = level
                    row["verified"] = True

    rv = st.session_state.get("quiz_review")
    if rv and rv["skill"] == skill:
        st.subheader(f"Result: {rv['score']}/{rv['total']}  →  verified level {rv['level']}/5")
        delta = rv["level"] - (st.session_state.quiz_results.get(skill, {}).get("self_rating") or 0)
        if delta < 0:
            st.warning("Your verified level is lower than your self-rating. Good to know before an interview!")
        elif delta > 0:
            st.success("You know more than you thought!")
        for it in rv["items"]:
            (st.success if it["ok"] else st.error)(f"{it['q']}  \nYour answer: {it['your']}")
            if not it["ok"]:
                st.write(f"Correct answer: **{it['right']}**")
            if it["why"]:
                st.caption(it["why"])

    qr = st.session_state.quiz_results
    if qr:
        st.subheader("Your verified skills")
        st.dataframe(pd.DataFrame(
            [{"Skill": k, "Self-rating": v.get("self_rating"), "Score": f"{v['score']}/{v['total']}",
              "Verified level": v["level"]} for k, v in qr.items()]), hide_index=True)
