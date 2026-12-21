"""
state.py - the app's memory (st.session_state) and non-blocking auto-saving.

Everything in DEFAULTS is saved under the key "v2" of the user's record, so this app can
share a database with older versions without mixing data up.
Saving runs in a background thread, so the page never freezes while Firestore answers.
"""
import copy
import hashlib
import json
import threading

import streamlit as st

from core import kb, storage

SCHEMA = "v2"
DEFAULTS = {
    "profile": None,
    "interest_chat": [], "interest_summary": None,
    "picks": {"main": None, "optional": []}, "fit_notes": {},
    "active": None,
    "gaps": {}, "roadmaps": {}, "done": {}, "projects": {}, "questions": {},
    "quiz_results": {}, "interview_scores": [], "interview_fb": {}, "chat": [],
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
    data = (data or {}).get(SCHEMA, {})
    for k, v in DEFAULTS.items():
        st.session_state[k] = copy.deepcopy(data.get(k, v))
    st.session_state["_saved_hash"] = _digest(snapshot())


def autosave():
    """Runs at the end of every page. Saves in the background, only if something changed."""
    user = st.session_state.get("user")
    if not user:
        return                                    # guest mode: nothing is saved
    box = st.session_state.get("_save_box")
    if box and box.get("failed"):                 # the last background save failed: try again
        st.session_state["_saved_hash"] = None
        st.session_state["_save_box"] = None
    snap = snapshot()
    digest = _digest(snap)
    if digest == st.session_state.get("_saved_hash"):
        return
    thread = st.session_state.get("_save_thread")
    if thread is not None and thread.is_alive():
        return                                    # a save is still running; the next page run saves again
    box = {"failed": False}

    def work(username, payload):
        try:
            storage.save_user_data(username, payload)
        except Exception:
            box["failed"] = True

    thread = threading.Thread(target=work, args=(user, {SCHEMA: copy.deepcopy(snap)}), daemon=True)
    thread.start()
    st.session_state["_save_thread"] = thread
    st.session_state["_save_box"] = box
    st.session_state["_saved_hash"] = digest


# ------------------------------------------------------------------ picks and the active plan
def picked_ids():
    p = st.session_state.get("picks") or {}
    ids = [p.get("main")] if p.get("main") else []
    return ids + [c for c in p.get("optional", []) if c and c not in ids]


def main_id():
    return (st.session_state.get("picks") or {}).get("main")


def active_id():
    ids = picked_ids()
    cur = st.session_state.get("active")
    return cur if cur in ids else (ids[0] if ids else None)


def career_label(cid):
    c = kb.career(cid)
    if not c:
        return str(cid)
    return f"{c['title']} ({'Main' if cid == main_id() else 'Optional'})"


def plan_selector(key):
    """Dropdown to choose which of the 1-3 picked careers a page should work on."""
    ids = picked_ids()
    if not ids:
        return None
    cur = active_id()
    if len(ids) > 1:
        cur = st.selectbox("Which plan are you working on?", ids, index=ids.index(cur),
                           format_func=career_label, key=f"plan_{key}")
    st.session_state["active"] = cur
    return cur


def levels():
    return kb.skill_levels(st.session_state.profile or {}, st.session_state.get("quiz_results"))


# ------------------------------------------------------------------ text for prompts
LANG_RULES = {
    "English": "Write in simple English: short sentences, everyday words, no jargon.",
    "हिन्दी (Hindi)": "Write every text value in simple Hindi (Devanagari script) using everyday words. "
                      "Keep JSON keys, exam names and official terms in English.",
    "मराठी (Marathi)": "Write every text value in simple Marathi (Devanagari script) using everyday words. "
                       "Keep JSON keys, exam names and official terms in English.",
}


def language():
    return (st.session_state.get("profile") or {}).get("language", "English")


def lang_rule():
    return LANG_RULES.get(language(), LANG_RULES["English"])


def profile_text():
    p = st.session_state.profile or {}
    interests = ", ".join(kb.interests().get(i, i) for i in p.get("interests", [])) or "not told yet"
    conf = ", ".join(p.get("skills_confident", [])) or "none"
    little = ", ".join(p.get("skills_little", [])) or "none"
    where = ", ".join(x for x in (p.get("district"), p.get("state")) if x) or "India (rural or semi-urban)"
    return (f"Student from {where}. Education: {p.get('stage', '')}"
            f"{' - ' + p['stream_label'] if p.get('stream_label') else ''}. Marks: {p.get('marks', 'not told')}. "
            f"Wants: {p.get('goal', 'not sure')}. Interests: {interests}. "
            f"Confident skills: {conf}. Knows a little: {little}.")


NEED_TEXT = {"profile": "your Profile", "main": "your Career Options", "gaps": "your Skill Gaps", "roadmap": "your Roadmap"}


def need(*keys):
    """Shows a friendly warning (with a button to fix it) and returns False if a step is missing."""
    from core import nav
    where = {"profile": nav.P_PROFILE, "main": nav.P_CAREERS, "gaps": nav.P_GAPS, "roadmap": nav.P_ROADMAP}
    for k in keys:
        ok = True
        if k == "profile":
            ok = bool(st.session_state.get("profile"))
        elif k == "main":
            ok = bool(main_id())
        elif k == "gaps":
            ok = bool(st.session_state.get("gaps", {}).get(active_id()))
        elif k == "roadmap":
            ok = bool(st.session_state.get("roadmaps", {}).get(active_id()))
        if not ok:
            st.warning(f"Please complete **{NEED_TEXT[k]}** first.")
            st.button(f"Go to {where[k]}", on_click=nav.go, args=(where[k],), key=f"need_{k}_{keys}")
            return False
    return True
