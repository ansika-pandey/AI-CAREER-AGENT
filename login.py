"""
login.py - username + PIN login, and automatic restore after a page refresh.

How refresh-proof saving works:
  1. After login we put ?u=<username>&t=<secret token> in the page URL.
  2. A refresh keeps the URL, so the app reads u and t, checks the token in the
     database, and loads the saved data again.
(Anyone who has your full URL can open your account, so do not share the
browser URL. Use the Share button inside the app instead.)
"""
import streamlit as st

from core import state, storage


def _start_session(username, doc):
    state.load_into_state(doc.get("data", {}))
    st.session_state["user"] = username
    st.session_state["token"] = doc["token"]
    st.query_params["u"] = username
    st.query_params["t"] = doc["token"]


def _restore_from_url():
    u = st.query_params.get("u")
    t = st.query_params.get("t")
    if u and t:
        try:
            doc = storage.login_with_token(u, t)
        except Exception as e:
            st.error(f"Could not reach the database: {e}")
            return False
        if doc:
            _start_session(u.strip().lower(), doc)
            return True
    return False


def gate():
    """Returns True when the student is logged in (or using guest mode)."""
    if st.session_state.get("user") or st.session_state.get("guest"):
        return True
    if _restore_from_url():
        return True

    st.title("🧭 CareerCompass AI")
    st.write("Log in or create an account so your progress is saved, even if you refresh the page.")
    username = st.text_input("Username", key="login_user")
    pin = st.text_input("PIN (at least 4 characters)", type="password", key="login_pin")
    c1, c2 = st.columns(2)
    if c1.button("Log in / Create account", type="primary"):
        try:
            ok, msg, doc = storage.register_or_login(username, pin)
        except Exception as e:
            st.error(f"Could not reach the database: {e}")
            return False
        if ok:
            _start_session(username.strip().lower(), doc)
            st.rerun()
        else:
            st.error(msg)
    if c2.button("Continue as guest (not saved)"):
        st.session_state["guest"] = True
        st.rerun()
    return False


def sidebar_status():
    if st.session_state.get("user"):
        st.sidebar.success(f"Saved as: {st.session_state['user']}")
        if st.sidebar.button("Log out"):
            st.session_state.clear()
            st.query_params.clear()
            st.rerun()
    else:
        st.sidebar.warning("Guest mode: progress is not saved.")
        if st.sidebar.button("Log in to save"):
            st.session_state.clear()
            st.query_params.clear()
            st.rerun()
