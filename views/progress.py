"""progress.py - dashboard, verified skills and the adaptive re-plan."""
import json

import pandas as pd
import streamlit as st

from core.planner import build_roadmap
from core.state import need


def render():
    st.header("📈 Progress dashboard")
    if st.session_state.get("flash"):
        st.success(st.session_state.pop("flash"))
    if not need("profile", "target", "roadmap"):
        return

    rm = st.session_state.roadmap
    total = sum(len(p["tasks"]) for p in rm["phases"])
    done = sum(1 for v in st.session_state.done.values() if v)
    pct = done / total if total else 0
    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Tasks done", f"{done}/{total}")
    m2.metric("Roadmap complete", f"{int(pct * 100)}%")
    if st.session_state.gaps:
        gl = st.session_state.gaps["gaps"]
        req = sum(x["required"] for x in gl) or 1
        cur = sum(min(x["current"], x["required"]) for x in gl)
        m3.metric("Skill readiness", f"{int(cur / req * 100)}%")
    scores = st.session_state.interview_scores
    if scores:
        m4.metric("Interview average", f"{sum(s['score'] for s in scores) / len(scores):.1f}/10")
    st.progress(pct, text="Overall progress")
    for i, p in enumerate(rm["phases"]):
        d = sum(1 for j in range(len(p["tasks"])) if st.session_state.done.get(f"p{i}t{j}"))
        st.write(f"**{p['period']} - {p['focus']}**")
        st.progress(d / len(p["tasks"]) if p["tasks"] else 0, text=f"{d}/{len(p['tasks'])} tasks")

    qr = st.session_state.quiz_results
    if qr:
        st.subheader("✅ Verified skills")
        st.dataframe(pd.DataFrame(
            [{"Skill": k, "Self-rating": v.get("self_rating"), "Quiz score": f"{v['score']}/{v['total']}",
              "Verified level": v["level"]} for k, v in qr.items()]), hide_index=True)

    st.divider()
    st.subheader("🔄 Adaptive re-plan")
    st.write("Falling behind or moving faster? The AI will rebuild your remaining plan.")
    left = st.slider("Weeks remaining", 1, 24, 6)
    hrs = st.slider("Hours per week now", 2, 40, 8)
    note = st.text_input("What has been hard or easy?", "Maths is hard, coding is easy")
    if st.button("Re-plan with AI", type="primary"):
        finished, pending = [], []
        for i, p in enumerate(rm["phases"]):
            for j, t in enumerate(p["tasks"]):
                (finished if st.session_state.done.get(f"p{i}t{j}") else pending).append(t)
        extra = ("Completed tasks (do not repeat): " + json.dumps(finished) +
                 "\nPending tasks (reprioritise): " + json.dumps(pending) +
                 f"\nStudent feedback: {note}\n")
        data = build_roadmap(left, hrs, extra, "Re-planning...")
        if data:
            st.session_state.roadmap = data
            st.session_state.done = {}
            st.session_state.share_link = None
            st.session_state.flash = "Roadmap updated! Open Roadmap to see your new plan."
            st.rerun()
