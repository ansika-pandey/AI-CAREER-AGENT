"""
planner.py - builds the roadmap (any number of weeks and hours).

The plan is split into phases and each phase is written by a separate AI request. All
requests run at the same time, so even long plans are fast. clean_phase() repairs the
AI's answer if its shape is unexpected.
"""
import json
import math

import streamlit as st

from core import kb
from core.ai import run_parallel
from core.prompts import SAFE_RULES
from core.state import lang_rule, levels, profile_text

THEMES = {
    "exam": ["Foundation: understand the exam, syllabus and eligibility, and rebuild basics",
             "Core subjects: maths, reasoning, general awareness and language",
             "Weak areas: fix the skill gaps with daily practice",
             "Practice: previous-year papers and topic tests",
             "Mock tests: full-length tests and error analysis",
             "Fitness, documents, forms and interview or medical preparation",
             "Final revision and exam-day plan",
             "Backup plan: next attempt or an alternative route"],
    "skill": ["Learn the basics in a free or low-cost course",
              "Practise core tasks every day and keep samples of your work",
              "Advanced skills, safety and quality standards",
              "Earn while learning: helper job, apprenticeship or small orders",
              "Certificate and documents",
              "Find a job or your first customers",
              "Grow: better tools and more skills",
              "Review and plan the next stage"],
    "study": ["Understand the course, entrance exam and eligibility; collect documents",
              "Rebuild class 11-12 basics (NCERT) needed for the entrance",
              "Practise topic by topic and fix gaps",
              "Previous papers and mock tests",
              "Forms, counselling and scholarships",
              "Bridge skills: English, computer basics and self-study habits",
              "College preparation",
              "Backup options"],
    "business": ["Learn the trade and the local market; talk to customers and suppliers",
                 "Free training (KVK, RSETI, Skill India) in your core skill",
                 "Practise and make your first products or services",
                 "Money basics: costing, savings, bank account, schemes (Mudra, SHG)",
                 "Start small: first customers and a daily sales record",
                 "Registration, digital tools and marketing",
                 "Improve quality and grow",
                 "Review and plan the next stage"],
}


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


def phase_count(weeks):
    if weeks <= 1:
        return 1
    if weeks <= 16:
        return min(4, weeks)
    return 6 if weeks <= 52 else 8


def roadmap_jobs(career_obj, rows, weeks, hours, extra=""):
    n = phase_count(weeks)
    themes = THEMES[career_obj["kind"]]
    base, rest = divmod(weeks, n)
    jobs, periods, start = {}, [], 1
    for i in range(n):
        length = base + (1 if i < rest else 0)
        end = start + length - 1
        theme = themes[round(i * (len(themes) - 1) / max(n - 1, 1))]
        label = f"Week {start}" if start == end else f"Weeks {start}-{end}"
        prompt = (
            "You are a learning-path designer for a young person from rural India.\n"
            f"{lang_rule()} {SAFE_RULES}\n"
            f"Student: {profile_text()}\n{kb.career_brief(career_obj)}\n"
            f"Skill gaps (current/needed 0-5): {json.dumps(rows)}\n"
            f"Free platforms you may name (use ONLY these names, never invent course names or web addresses):\n{kb.resources_text()}\n"
            + extra +
            f"The student studies {hours} hours per week. The full plan has {weeks} weeks in {n} phases written separately. "
            f"You are writing ONLY phase {i + 1} of {n}: {label}. Phase theme: {theme}. "
            "Cover only this phase's theme. Give 3 to 6 concrete tasks as plain text strings, each starting with a verb and "
            f"showing the estimated hours, fitting within {hours * length} total hours, and one milestone. "
            f'Return ONLY JSON: {{"period":"{label}","focus":"","tasks":[""],"milestone":""}}'
        )
        jobs[f"phase{i}"] = (prompt, True)
        periods.append(label)
        start = end + 1
    return jobs, periods


def build_roadmap(career_obj, weeks, hours, extra="", msg="Building your roadmap..."):
    rows = kb.gap_rows(career_obj, levels())
    jobs, periods = roadmap_jobs(career_obj, rows, int(weeks), int(hours), extra)
    res = run_parallel(jobs, msg)
    phases = []
    for name, period in zip(jobs, periods):
        if res[name] is None:
            return None
        phases.append(clean_phase(res[name], period))
    return {"phases": phases, "weeks": int(weeks), "hours": int(hours)}
