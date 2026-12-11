"""feedback.py - students send feedback; only the app owner can read it (admin page)."""
import re
import time

import streamlit as st

from core import mailer, storage


def render():
    st.header("💬 Send feedback")
    st.write("Tell us what worked, what didn't, or what you'd like to see next. "
             "Only the app owner can read your feedback.")

    if st.session_state.pop("_clear_fb", False):       # clear the boxes after a successful send
        st.session_state["fb_msg"] = ""
        st.session_state["fb_email"] = st.session_state.get("email", "")
    if st.session_state.get("flash"):
        st.success(st.session_state.pop("flash"))

    if "fb_email" not in st.session_state:
        st.session_state["fb_email"] = st.session_state.get("email", "")   # prefill from the account

    rating = st.select_slider("How would you rate CareerCompass AI?", options=[1, 2, 3, 4, 5], value=4,
                              format_func=lambda n: "⭐" * n)
    message = st.text_area("Your feedback", max_chars=1500, key="fb_msg")
    email = st.text_input("Email (optional, only if you'd like a reply)", key="fb_email")

    if st.button("Send feedback", type="primary"):
        if len(message.strip()) < 3:
            st.warning("Please write a few words of feedback.")
        elif email.strip() and not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", email.strip()):
            st.warning("That email address doesn't look right. Leave it empty or fix it.")
        elif time.time() - st.session_state.get("_last_fb", 0) < 20:
            st.warning("Please wait a few seconds before sending another one.")
        else:
            try:
                storage.add_feedback(st.session_state.get("user"), rating, message.strip(),
                                     email.strip(), st.session_state.get("page", ""))
                mailer.notify_owner_of_feedback(rating, message.strip(), st.session_state.get("user"),
                                                email.strip(), st.session_state.get("page", ""))
                st.session_state["_last_fb"] = time.time()
                st.session_state["_clear_fb"] = True
                st.session_state["flash"] = "Thank you! Your feedback was sent."
                st.rerun()
            except Exception as e:
                st.error(f"Could not send feedback right now: {e}")
