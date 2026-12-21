"""
login.py - log in, create an account (with email check) and reset a forgotten password.

How refresh-proof saving works:
  1. After login we put ?u=<username>&t=<secret token> in the page URL.
  2. A refresh keeps the URL, so the app reads u and t, checks the token in the
     database, and loads the saved data again.
(Anyone who has your full URL can open your account, so do not share the
browser URL. Use the Share button inside the app instead.)
"""
import streamlit as st

from core import state, storage, verify

MODES = ["Log in", "Create account", "Forgot password"]


def _start_session(username, doc):
    state.load_into_state(doc.get("data", {}))
    st.session_state["user"] = username
    st.session_state["token"] = doc["token"]
    st.session_state["email"] = doc.get("email", "")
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


# ---------------------------------------------------------------- the three forms
def _login_form():
    username = st.text_input("Username", key="login_user")
    password = st.text_input("Password", type="password", key="login_pin")
    if st.button("Log in", type="primary"):
        try:
            ok, msg, doc = storage.login(username, password)
        except Exception as e:
            st.error(f"Could not reach the database: {e}")
            return
        if ok:
            _start_session(username.strip().lower(), doc)
            st.rerun()
        else:
            st.error(msg)


def _finish_signup(pending):
    ok, msg, doc = storage.create_account(pending["username"], pending["password"], pending["email"])
    st.session_state.pop("signup", None)
    if ok:
        _start_session(pending["username"], doc)
        st.rerun()
    else:
        st.error(msg)


def _signup_form():
    pending = st.session_state.get("signup")
    if pending:                                          # step 2: type the emailed code
        st.info(f"We sent a 6-digit code to {storage.mask_email(pending['email'])}. "
                "Check your spam folder if you don't see it.")
        code_for_dev = verify.dev_code("signup_code")
        if code_for_dev:
            st.warning(f"Dev mode: your code is {code_for_dev}")
        code = st.text_input("Verification code", max_chars=6, key="su_code")
        c1, c2 = st.columns(2)
        if c1.button("Verify and create account", type="primary"):
            ok, msg, _ = verify.check("signup_code", code)
            if ok:
                _finish_signup(pending)
            else:
                st.error(msg)
                if "signup_code" not in st.session_state:   # code expired or used up
                    st.session_state.pop("signup", None)
        if c2.button("Back"):
            st.session_state.pop("signup", None)
            st.session_state.pop("signup_code", None)
            st.rerun()
        return

    username = st.text_input("Choose a username", key="su_user")
    email = st.text_input("Email (used to reset your password if you forget it)", key="su_email")
    p1 = st.text_input(f"Password (at least {storage.MIN_PASSWORD} characters)", type="password", key="su_p1")
    p2 = st.text_input("Confirm password", type="password", key="su_p2")
    if st.button("Create account", type="primary"):
        try:
            err = storage.check_new_account(username, p1, email)
        except Exception as e:
            err = f"Could not reach the database: {e}"
        if not err and p1 != p2:
            err = "The two passwords do not match."
        if err:
            st.error(err)
            return
        pending = {"username": username.strip().lower(), "password": p1,
                   "email": storage.normalize_email(email)}
        if verify.available():
            ok, msg = verify.start("signup_code", pending["email"],
                                   "Your CareerCompass AI verification code",
                                   "Welcome to CareerCompass AI! Use this code to finish creating your account.")
            if ok:
                st.session_state["signup"] = pending
                st.rerun()
            else:
                st.error(msg)
        else:
            st.caption("Email verification is not set up on this app, so your email was not checked.")
            _finish_signup(pending)


def _reset_form():
    if not verify.available():
        st.info("Password reset by email is not set up on this app yet. Please contact the app owner.")
        return
    if st.session_state.get("reset_pending"):             # step 2: code + new password
        st.info("If that email is registered, we sent a 6-digit code to it. "
                "Check your spam folder if you don't see it.")
        code_for_dev = verify.dev_code("reset_code")
        if code_for_dev:
            st.warning(f"Dev mode: your code is {code_for_dev}")
        code = st.text_input("Verification code", max_chars=6, key="rs_code")
        p1 = st.text_input(f"New password (at least {storage.MIN_PASSWORD} characters)",
                           type="password", key="rs_p1")
        p2 = st.text_input("Confirm new password", type="password", key="rs_p2")
        c1, c2 = st.columns(2)
        if c1.button("Reset password", type="primary"):
            if p1 != p2:
                st.error("The two passwords do not match.")
            elif len(p1) < storage.MIN_PASSWORD:
                st.error(f"Password must be at least {storage.MIN_PASSWORD} characters.")
            else:
                ok, msg, extra = verify.check("reset_code", code)
                if not ok:
                    st.error(msg)
                    if "reset_code" not in st.session_state:
                        st.session_state.pop("reset_pending", None)
                elif not extra.get("username"):
                    st.error("That code is not correct.")
                else:
                    ok2, msg2 = storage.set_password(extra["username"], p1)
                    st.session_state.pop("reset_pending", None)
                    if ok2:
                        st.session_state["_auth_next"] = "Log in"
                        st.session_state["auth_flash"] = "Password updated. You can log in now."
                        st.rerun()
                    else:
                        st.error(msg2)
        if c2.button("Back"):
            st.session_state.pop("reset_pending", None)
            st.session_state.pop("reset_code", None)
            st.rerun()
        return

    email = st.text_input("The email you used to create your account", key="rs_email")
    if st.button("Send reset code", type="primary"):
        email = storage.normalize_email(email)
        if not storage.valid_email(email):
            st.error("Please enter a valid email address.")
            return
        try:
            uname = storage.find_username_by_email(email)
        except Exception as e:
            st.error(f"Could not reach the database: {e}")
            return
        if uname and storage.is_admin_name(uname):
            uname = None
        ok, msg = verify.start("reset_code", email, "Reset your CareerCompass AI password",
                               "Use this code to choose a new password for your account.",
                               extra={"username": uname}, send=bool(uname))
        if ok:
            st.session_state["reset_pending"] = True
            st.rerun()
        else:
            st.error(msg)


# ---------------------------------------------------------------- entry points
def gate():
    """Returns True when the student is logged in (or using guest mode)."""
    if st.session_state.get("user") or st.session_state.get("guest"):
        return True
    if _restore_from_url():
        return True

    if "_auth_next" in st.session_state:                 # set before the radio is created
        st.session_state["auth_mode"] = st.session_state.pop("_auth_next")

    st.title("🧭 CareerCompass AI")
    st.write("Log in or create an account so your progress is saved, even if you refresh the page.")
    if st.session_state.get("auth_flash"):
        st.success(st.session_state.pop("auth_flash"))
    mode = st.radio("", MODES, horizontal=True, key="auth_mode", label_visibility="collapsed")
    if mode == "Log in":
        _login_form()
    elif mode == "Create account":
        _signup_form()
    else:
        _reset_form()

    st.divider()
    if st.button("Continue as guest (not saved)"):
        st.session_state["guest"] = True
        storage.bump_stat("guest_sessions")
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
