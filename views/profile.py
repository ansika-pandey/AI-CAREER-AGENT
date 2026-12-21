"""profile.py - tell us about yourself (works for 10th pass up to graduates), plus an optional AI interest guide."""
import streamlit as st

from core import kb, nav
from core.ai import safe
from core.prompts import interest_chat_prompt, interest_summary_prompt


def _idx(options, value, default=0):
    return options.index(value) if value in options else default


def _begin_edit():
    st.session_state["edit_profile"] = True


def _cancel_edit():
    st.session_state["edit_profile"] = False


def _summary(prof):
    st.success(f"Welcome back, {prof.get('name', '')}! Your saved profile is ready. You don't need to fill anything in again.")
    c1, c2 = st.columns(2)
    c1.write(f"**Education:** {prof.get('stage', '')}")
    if prof.get("stream_label"):
        c1.write(f"**Stream / field:** {prof['stream_label']}")
    c1.write(f"**Place:** {', '.join(x for x in (prof.get('district'), prof.get('state')) if x) or '-'}")
    c1.write(f"**Advice language:** {prof.get('language', 'English')}")
    c2.write(f"**Wants:** {prof.get('goal', '')}")
    c2.write("**Interests:** " + (", ".join(kb.interests().get(i, i) for i in prof.get("interests", [])) or "-"))
    c2.write("**Confident in:** " + (", ".join(prof.get("skills_confident", [])) or "-"))
    c2.write("**Knows a little:** " + (", ".join(prof.get("skills_little", [])) or "-"))
    st.button("✏️ Edit profile", on_click=_begin_edit)
    nav.next_button(nav.P_PROFILE, label="Next step: Explore exams and paths →")


def _interest_guide():
    chat = st.session_state.interest_chat
    summary = st.session_state.interest_summary
    with st.expander("🤖 Not sure what you like? Talk to our AI guide (optional)", expanded=bool(chat and not summary)):
        if not chat:
            st.write("Answer a few easy questions and the guide will find your interests. It takes about 3 minutes.")
            if st.button("Start the chat", key="ig_start"):
                reply = safe(interest_chat_prompt([]), as_json=False, msg="The guide is getting ready...")
                if reply:
                    chat.append({"role": "assistant", "content": reply})
                    st.rerun()
            return
        for m in chat:
            st.chat_message(m["role"]).write(m["content"])
        user_turns = sum(1 for m in chat if m["role"] == "user")
        if summary:
            st.success(summary.get("summary", "Done!"))
            names = [kb.interests().get(i, i) for i in summary.get("interests", [])]
            st.write("**Interests found:** " + (", ".join(names) or "-"))
            if summary.get("ideas"):
                st.write("**Ideas to explore:** " + ", ".join(str(x) for x in summary["ideas"]))
            st.caption("These interests are pre-selected in the form below. You can change them.")
            if st.button("Start the chat again", key="ig_reset"):
                st.session_state.interest_chat = []
                st.session_state.interest_summary = None
                st.rerun()
            return
        with st.form("ig_form", clear_on_submit=True):
            answer = st.text_input("Your answer")
            sent = st.form_submit_button("Send")
        if sent and answer.strip():
            chat.append({"role": "user", "content": answer.strip()})
            reply = safe(interest_chat_prompt(chat), as_json=False, msg="The guide is thinking...")
            if reply:
                chat.append({"role": "assistant", "content": reply})
            st.rerun()
        if user_turns >= 3 and st.button("Finish and show my interests", key="ig_finish", type="primary"):
            data = safe(interest_summary_prompt(chat), msg="Finding your interests...")
            if isinstance(data, dict):
                valid = [i for i in data.get("interests", []) if i in kb.interests()]
                st.session_state.interest_summary = {
                    "interests": valid, "summary": str(data.get("summary", "")),
                    "ideas": [str(x) for x in (data.get("ideas") or [])][:6]}
                st.rerun()


def _form(prof):
    stages = [s for s, _ in kb.STAGES]
    stage = st.selectbox("Where are you in your studies right now?", stages,
                         index=_idx(stages, prof.get("stage"), 2), key="p_stage")
    level = kb.level_of_stage(stage)
    summary = st.session_state.interest_summary or {}
    default_interests = [i for i in (prof.get("interests") or summary.get("interests") or []) if i in kb.interests()]

    with st.form("profile_form"):
        name = st.text_input("Your name", value=prof.get("name", ""))
        c1, c2 = st.columns(2)
        state_name = c1.text_input("State", value=prof.get("state", ""))
        district = c2.text_input("District or village (optional)", value=prof.get("district", ""))
        langs = kb.LANGUAGES
        language = st.selectbox("Language for advice and answers", langs, index=_idx(langs, prof.get("language"), 0))

        if stage == "10th pass":
            opts = kb.STREAMS_PLAN
            labels = [l for l, _ in opts]
            pick = st.selectbox("Which stream are you thinking of for 11th and 12th? (optional)", labels,
                                index=_idx(labels, prof.get("stream_label"), 0))
            stream_label, stream = pick, dict(opts)[pick]
        elif stage in ("Studying in 11th or 12th", "12th pass"):
            opts = kb.STREAMS_12
            labels = [l for l, _ in opts]
            pick = st.selectbox("Your stream", labels, index=_idx(labels, prof.get("stream_label"), 0))
            stream_label, stream = pick, dict(opts)[pick]
        elif level == "diploma":
            opts = kb.DIPLOMA_FIELDS
            labels = [l for l, _ in opts]
            pick = st.selectbox("Your diploma or ITI area", labels, index=_idx(labels, prof.get("stream_label"), 0))
            stream_label, stream = pick, dict(opts)[pick]
        else:
            opts = kb.DEGREE_FIELDS
            labels = [l for l, _ in opts]
            pick = st.selectbox("Your degree subject", labels, index=_idx(labels, prof.get("stream_label"), 0))
            stream_label, stream = pick, dict(opts)[pick]

        marks = st.selectbox("Your marks in the last exam (optional)", kb.MARKS, index=_idx(kb.MARKS, prof.get("marks"), 0))
        goal = st.selectbox("What do you want to do next?", kb.GOALS, index=_idx(kb.GOALS, prof.get("goal"), len(kb.GOALS) - 1))
        interests = st.multiselect("What do you like? Choose any.", list(kb.interests()), default=default_interests,
                                   format_func=lambda i: kb.interests()[i])
        skill_list = kb.skills()
        confident = st.multiselect("Skills you are confident in", skill_list,
                                   default=[s for s in prof.get("skills_confident", []) if s in skill_list])
        little = st.multiselect("Skills you know a little", skill_list,
                                default=[s for s in prof.get("skills_little", []) if s in skill_list])
        saved = st.form_submit_button("Save profile", type="primary")

    if prof:
        st.button("Cancel", on_click=_cancel_edit)
    if saved:
        if not name.strip():
            st.error("Please enter your name.")
            return
        st.session_state.profile = {
            "name": name.strip(), "language": language, "state": state_name.strip(), "district": district.strip(),
            "stage": stage, "level": level, "stream": stream, "stream_label": stream_label, "marks": marks,
            "goal": goal, "interests": interests, "skills_confident": confident,
            "skills_little": [s for s in little if s not in confident]}
        st.session_state["edit_profile"] = False
        st.rerun()


def render():
    prof = st.session_state.profile
    st.caption(nav.step_text(nav.P_PROFILE))
    st.header("👤 Your profile" if prof and not st.session_state.get("edit_profile") else "👤 Tell us about yourself")
    if prof and not st.session_state.get("edit_profile"):
        _summary(prof)
        return
    st.write("This takes 2 minutes. We use it to show only the exams and careers that fit you. "
             "You can edit it any time. We never ask for phone numbers or ID numbers.")
    _interest_guide()
    _form(prof or {})
