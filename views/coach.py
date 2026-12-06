"""coach.py - chat with an AI coach that knows the student's profile and progress."""
import streamlit as st

from core.ai import safe
from core.prompts import coach_prompt
from core.state import need


def render():
    st.header("💬 AI career coach")
    if not need("profile"):
        return
    for m in st.session_state.chat:
        st.chat_message(m["role"]).write(m["content"])
    q = st.chat_input("Ask anything about your career...")
    if q:
        st.session_state.chat.append({"role": "user", "content": q})
        history = "\n".join(f"{m['role']}: {m['content']}" for m in st.session_state.chat[-8:])
        done = sum(1 for v in st.session_state.done.values() if v)
        ans = safe(coach_prompt(history, done), as_json=False)
        if ans:
            st.session_state.chat.append({"role": "assistant", "content": ans})
        st.session_state.chat = st.session_state.chat[-30:]     # keep saved data small
        st.rerun()
