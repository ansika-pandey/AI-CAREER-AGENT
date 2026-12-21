"""account.py - lets a logged-in student add or change the recovery email (sidebar box)."""
import streamlit as st

from core import storage, verify


def recovery_box():
    user = st.session_state.get("user")
    if not user or storage.is_admin_name(user):
        return
    with st.sidebar.expander("📧 Recovery email"):
        current = st.session_state.get("email", "")
        if current:
            st.write(f"Saved: **{storage.mask_email(current)}**")
            st.caption("This email is used if you forget your password.")
        else:
            st.warning("No recovery email yet. Add one so you can reset your password if you forget it.")

        pending = st.session_state.get("addmail")
        if pending:
            st.info(f"Code sent to {storage.mask_email(pending)}.")
            dev = verify.dev_code("addmail_code")
            if dev:
                st.warning(f"Dev mode: your code is {dev}")
            code = st.text_input("Verification code", max_chars=6, key="am_code")
            if st.button("Confirm email"):
                ok, msg, _ = verify.check("addmail_code", code)
                if not ok:
                    st.error(msg)
                    if "addmail_code" not in st.session_state:
                        st.session_state.pop("addmail", None)
                else:
                    ok2, msg2 = storage.set_email(user, pending)
                    st.session_state.pop("addmail", None)
                    if ok2:
                        st.session_state["email"] = pending
                        st.success(msg2)
                    else:
                        st.error(msg2)
            if st.button("Cancel", key="am_cancel"):
                st.session_state.pop("addmail", None)
                st.rerun()
            return

        email = st.text_input("New email address" if current else "Email address", key="am_email")
        if st.button("Change email" if current else "Save email"):
            email = storage.normalize_email(email)
            if not storage.valid_email(email):
                st.error("Please enter a valid email address.")
                return
            owner = storage.find_username_by_email(email)
            if owner and owner != user:
                st.error("That email is already used by another account.")
            elif verify.available():
                ok, msg = verify.start("addmail_code", email, "Confirm your CareerCompass AI email",
                                       "Use this code to confirm your recovery email.")
                if ok:
                    st.session_state["addmail"] = email
                    st.rerun()
                else:
                    st.error(msg)
            else:
                ok, msg = storage.set_email(user, email)
                if ok:
                    st.session_state["email"] = email
                    st.success(msg + " (not verified: email sending is not set up)")
                else:
                    st.error(msg)
