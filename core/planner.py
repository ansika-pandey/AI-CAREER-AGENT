"""
planner.py - builds the roadmap.

The roadmap is split into up to 4 phases and each phase is written by a separate
AI request. All requests run at the same time, so it is much faster than one
long request. clean_phase() repairs the AI's answer if its shape is unexpected.
"""
import json

import streamlit as st

from core.ai import run_parallel
from core.prompts import gaps_json
from core.state import profile_text

THEMES = ["Foundations: close the biggest skill gaps and build core fundamentals",
          "Core skills: deepen the main skills needed for the role",
          "Applied practice: apply skills through hands-on exercises and mini projects",
          "Portfolio and job readiness: capstone project, resume, interview preparation"]


def clean_phase(p, period):
    """Makes sure a phase always has period, focus, tasks (list of text) and milestone."""
    if isinstance(p, dict) and "tasks" not in p:
        if isinstance(p.get("phases"), list) and p["phases"]:
            p = p["phases"][0]
        elif len(p) == 1 and isinstance(list(p.values())[0], dict):
            p = list(p.values())[0]
    if not isinstance(p, dict):
        p = {}
    tasks = []
    for t in (p.get("tasks") or []):
        if isinstance(t, dict):
            t = " - ".join(str(v) for v in t.values() if v)
        if str(t).strip():
            tasks.append(str(t))
    return {
        "period": str(p.get("period") or period),
        "focus": str(p.get("focus") or "Learning focus"),
        "tasks": tasks or ["Review the key topics for this phase"],
        "milestone": str(p.get("milestone") or "Complete this phase's tasks"),
    }


def roadmap_jobs(weeks, hours, extra=""):
    n = min(4, weeks)
    base, rest = divmod(weeks, n)
    jobs, periods, start = {}, [], 1
    for i in range(n):
        length = base + (1 if i < rest else 0)
        end = start + length - 1
        theme = THEMES[round(i * 3 / max(n - 1, 1))]
        prompt = (
            "You are a learning-path designer.\nStudent profile: " + profile_text() + "\n"
            "Target role: " + st.session_state.target + "\n"
            "Skill gaps: " + gaps_json() + "\n"
            + extra +
            f"The student studies {hours} hours per week. The full plan has {weeks} weeks and is split "
            f"into {n} phases written separately. You are writing ONLY phase {i + 1} of {n}: "
            f"Weeks {start}-{end}. Phase theme: {theme}. "
            "Cover only this phase's theme and do not repeat topics that belong to other phases. "
            "Give 3-5 concrete tasks as plain text strings (name a real free resource where possible "
            f"and the estimated hours), fitting within {hours * length} total hours, and one milestone. "
            f'Return ONLY JSON: {{"period":"Weeks {start}-{end}","focus":"","tasks":[""],"milestone":""}}'
        )
        jobs[f"phase{i}"] = (prompt, True)
        periods.append(f"Weeks {start}-{end}")
        start = end + 1
    return jobs, periods


def build_roadmap(weeks, hours, extra="", msg="Building your roadmap..."):
    jobs, periods = roadmap_jobs(weeks, hours, extra)
    res = run_parallel(jobs, msg)
    phases = []
    for name, period in zip(jobs, periods):
        if res[name] is None:
            return None
        phases.append(clean_phase(res[name], period))
    return {"phases": phases}
