"""progress.py - dashboard, verified skills and the adaptive re-plan (any weeks and hours)."""
import json

import pandas as pd
import streamlit as st

from core import kb, nav
from core.planner import build_roadmap
from core.state import need, plan_selector


def render():
    st.caption(nav.step_text(nav.P_PROGRESS))
    st.header("📈 Your progress")
    if st.session_state.get("flash"):
        st.success(st.session_state.pop("flash"))
    if not need("profile", "main", "gaps", "roadmap"):
        return
    cid = plan_selector("progress")
    career = kb.career(cid)
    rm = st.session_state.roadmaps[cid]
    done_map = st.session_state.done.setdefault(cid, {})
    total = sum(len(p["tasks"]) for p in rm["phases"])
    done = sum(1 for v in done_map.values() if v)
    pct = done / total if total else 0
    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Tasks done", f"{done}/{total}")
    m2.metric("Roadmap complete", f"{int(pct * 100)}%")
    rows = st.session_state.gaps[cid]["rows"]
    req = sum(r["required"] for r in rows) or 1
    m3.metric("Skill readiness", f"{int(sum(min(r['current'], r['required']) for r in rows) / req * 100)}%")
    scores = st.session_state.interview_scores
    if scores:
        m4.metric("Interview average", f"{sum(s['score'] for s in scores) / len(scores):.1f}/10")
    st.progress(pct, text="Overall progress")
    for i, p in enumerate(rm["phases"]):
        d = sum(1 for j in range(len(p["tasks"])) if done_map.get(f"p{i}t{j}"))
        st.write(f"**{p['period']} - {p['focus']}**")
        st.progress(d / len(p["tasks"]) if p["tasks"] else 0, text=f"{d}/{len(p['tasks'])} tasks")

    qr = st.session_state.quiz_results
    if qr:
        st.subheader("✅ Verified skills")
        st.dataframe(pd.DataFrame([{"Skill": k, "Quiz score": f"{v['score']}/{v['total']}", "Verified level": v["level"]}
                                   for k, v in qr.items()]), hide_index=True)

    st.divider()
    st.subheader("🔄 Change my plan")
    st.write("Falling behind or moving faster? The AI will rebuild the rest of your plan.")
    c1, c2 = st.columns(2)
    left = c1.number_input("Weeks left", min_value=1, value=int(rm.get("weeks", 12)), step=1, key="replan_weeks")
    hrs = c2.number_input("Hours per week now", min_value=1, value=int(rm.get("hours", 10)), step=1, key="replan_hours")
    note = st.text_input("What has been hard or easy?", placeholder="e.g. Maths is hard, computer practice is easy")
    if st.button("Re-plan with AI", type="primary"):
        finished, pending = [], []
        for i, p in enumerate(rm["phases"]):
            for j, t in enumerate(p["tasks"]):
                (finished if done_map.get(f"p{i}t{j}") else pending).append(t)
        extra = ("Completed tasks (do not repeat): " + json.dumps(finished) +
                 "\nPending tasks (reprioritise): " + json.dumps(pending) + f"\nStudent feedback: {note}\n")
        data = build_roadmap(career, int(left), int(hrs), extra, "Re-planning...")
        if data:
            st.session_state.roadmaps[cid] = data
            st.session_state.done[cid] = {}
            st.session_state.share_link = None
            st.session_state.flash = "Your roadmap is updated. Open Roadmap to see it."
            st.rerun()
    nav.next_button(nav.P_PROGRESS)
