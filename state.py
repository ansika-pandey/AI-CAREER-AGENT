"""
state.py - the app's memory (st.session_state) and auto-saving.

Everything listed in DEFAULTS is saved to the database after each page run,
so the student's progress survives a browser refresh.
"""
import copy
import hashlib
import json

import streamlit as st

from core import storage

DEFAULTS = {
    "profile": None, "careers": None, "target": None, "gaps": None,
    "roadmap": None, "projects": None, "questions": None, "done": {}, "chat": [],
    "quiz_results": {}, "interview_scores": [], "interview_fb": {}, "jd_result": None,
}
PERSIST_KEYS = list(DEFAULTS)


def init_state():
    for k, v in DEFAULTS.items():
        if k not in st.session_state:
            st.session_state[k] = copy.deepcopy(v)


def snapshot():
    return {k: st.session_state.get(k) for k in PERSIST_KEYS}


def _digest(data):
    return hashlib.md5(json.dumps(data, sort_keys=True, default=str).encode()).hexdigest()


def load_into_state(data):
    for k, v in DEFAULTS.items():
        st.session_state[k] = copy.deepcopy(data.get(k, v))
    st.session_state["_saved_hash"] = _digest(snapshot())


def autosave():
    """Runs at the end of every page. Saves only if something changed."""
    user = st.session_state.get("user")
    if not user:
        return                                    # guest mode: nothing is saved
    snap = snapshot()
    digest = _digest(snap)
    if digest != st.session_state.get("_saved_hash"):
        try:
            storage.save_user_data(user, snap)
            st.session_state["_saved_hash"] = digest
        except Exception as e:
            st.sidebar.warning(f"Could not save progress: {e}")


def profile_text():
    p = st.session_state.profile
    skills = ", ".join(f"{s} (level {l}/5)" for s, l in p["skills"].items()) or "none"
    return (f"Education: {p['education']}, {p['year']} year. Interests: {p['interests']}. "
            f"Skills: {skills}. Career goal: {p['goal']}. "
            f"Preferred company type: {p.get('company', 'Any')} (tailor advice to this).")


NAMES = {"profile": "Profile", "target": "Career Paths (choose a target role)",
         "gaps": "Skill Gaps", "roadmap": "Roadmap"}


def need(*keys):
    """Shows a warning and returns False if a required step is missing."""
    for k in keys:
        if not st.session_state.get(k):
            st.warning(f"Please complete **{NAMES[k]}** first.")
            return False
    return True


def reset_plan():
    """Called when the target role changes: old plans no longer apply."""
    for k in ("gaps", "roadmap", "projects", "questions"):
        st.session_state[k] = None
    st.session_state["done"] = {}
    st.session_state["share_link"] = None
