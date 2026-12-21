"""
verify.py - one-time 6-digit codes sent by email.

The code is never stored in plain text: only a salted hash is kept in the user's own
session (server memory), it expires after 10 minutes and allows 5 wrong tries.
"""
import hashlib
import secrets
import time

import streamlit as st

from core import mailer, storage

TTL_SECONDS = 600
MAX_ATTEMPTS = 5


def available():
    """Can this app send codes (or show them in local dev mode)?"""
    return mailer.configured() or mailer.dev_mode()


def _hash(code, salt):
    return hashlib.sha256((salt + code).encode("utf-8")).hexdigest()


def start(slot, email, subject, intro, extra=None, send=True):
    """Creates a code and emails it. send=False pretends (used for unknown emails so the
    page does not reveal which emails are registered). Returns (ok, message)."""
    code = f"{secrets.randbelow(10 ** 6):06d}"
    salt = secrets.token_hex(4)
    entry = {"email": email, "salt": salt, "hash": _hash(code, salt),
             "expires": time.time() + TTL_SECONDS, "attempts": 0, "extra": extra or {}}
    if send:
        if not storage.throttle_email(email):
            return False, "Please wait a minute before asking for another code."
        if mailer.configured():
            body = (f"{intro}\n\nYour code: {code}\n\n"
                    "It expires in 10 minutes. If you did not ask for this, you can ignore this email.")
            try:
                mailer.send(email, subject, body)
            except Exception as e:
                return False, f"Could not send the email: {e}"
        elif mailer.dev_mode():
            entry["dev_code"] = code
        else:
            return False, "Email sending is not set up on this app yet."
    st.session_state[slot] = entry
    return True, "ok"


def dev_code(slot):
    """Only set in local dev mode."""
    return (st.session_state.get(slot) or {}).get("dev_code")


def check(slot, code):
    """Returns (ok, message, extra)."""
    entry = st.session_state.get(slot)
    if not entry:
        return False, "Please ask for a new code first.", {}
    if time.time() > entry["expires"]:
        st.session_state.pop(slot, None)
        return False, "That code has expired. Please ask for a new one.", {}
    entry["attempts"] += 1
    if entry["attempts"] > MAX_ATTEMPTS:
        st.session_state.pop(slot, None)
        return False, "Too many wrong tries. Please ask for a new code.", {}
    if not storage._eq(_hash((code or "").strip(), entry["salt"]), entry["hash"]):
        return False, "That code is not correct.", {}
    extra = entry["extra"]
    st.session_state.pop(slot, None)
    return True, "", extra
