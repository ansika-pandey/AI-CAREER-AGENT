"""gaps.py - which skills are missing for each chosen career (maths in code, explanations by AI)."""
import pandas as pd
import streamlit as st

from core import kb, nav
from core.ai import run_parallel
from core.prompts import gaps_prompt
from core.state import levels, need, picked_ids, plan_selector


def _analyse():
    ids, lv, rows_by, jobs = picked_ids(), levels(), {}, {}
    for pid in ids:
        c = kb.career(pid)
        rows_by[pid] = kb.gap_rows(c, lv)
        jobs[pid] = (gaps_prompt(c, rows_by[pid]), True)
    res = run_parallel(jobs, "Checking your skills against each career...")
    for pid in ids:
        data = res.get(pid)
        reasons = data.get("reasons") if isinstance(data, dict) and isinstance(data.get("reasons"), dict) else {}
        summary = str(data.get("summary", "")) if isinstance(data, dict) else ""
        st.session_state.gaps[pid] = {
            "summary": summary,
            "rows": [dict(r, reason=str(reasons.get(r["skill"], ""))) for r in rows_by[pid]]}


def render():
    st.caption(nav.step_text(nav.P_GAPS))
    st.header("📊 Your skill gaps")
    if not need("profile", "main"):
        return
    cid = plan_selector("gaps")
    if st.button("Check my skills", type="primary"):
        _analyse()
    g = st.session_state.gaps.get(cid)
    if not g:
        st.info("Press the button to compare your skills with what this career needs.")
        return
    verified = {k.lower() for k in st.session_state.quiz_results}
    if g.get("summary"):
        st.write(g["summary"])
    df = pd.DataFrame(g["rows"])
    st.bar_chart(df.set_index("skill")[["current", "required"]])
    for r in sorted(g["rows"], key=lambda x: x["current"] - x["required"]):
        gap = r["required"] - r["current"]
        icon = "🔴" if gap >= 3 else "🟠" if gap >= 1 else "🟢"
        badge = "  ✅ verified by quiz" if r["skill"].lower() in verified else ""
        st.write(f"{icon} **{r['skill']}**: level {r['current']} of {r['required']}{badge}")
        if r.get("reason"):
            st.caption(r["reason"])
    ids = picked_ids()
    if len(ids) > 1:
        missing = [{r["skill"] for r in st.session_state.gaps.get(p, {}).get("rows", []) if r["required"] > r["current"]}
                   for p in ids if st.session_state.gaps.get(p)]
        if len(missing) > 1:
            common = set.intersection(*missing)
            if common:
                st.info("Skills that help ALL your plans: " + ", ".join(sorted(common)))
    st.caption("Levels: 0 = none, 1 = a little, 3 = confident. Take the Skill Quiz to verify a level.")
    nav.next_button(nav.P_GAPS)
