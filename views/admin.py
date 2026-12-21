"""admin.py - owner-only dashboard: user counts, logins and feedback."""
from datetime import datetime, timedelta, timezone

import pandas as pd
import streamlit as st

from core import storage


def is_admin():
    admin = storage.admin_username()
    return bool(admin) and st.session_state.get("user") == admin


def _within_days(iso, days):
    try:
        t = datetime.fromisoformat(iso)
        return t >= datetime.now(timezone.utc) - timedelta(days=days)
    except Exception:
        return False


def render():
    if not is_admin():
        st.error("This page is only for the app owner.")
        return
    st.header("🛠️ Admin dashboard")
    st.caption("Times are in UTC. Only you can see this page.")
    try:
        stats = storage.get_stats()
        users = storage.list_users()
        feedback = storage.list_feedback()
    except Exception as e:
        st.error(f"Could not load data: {e}")
        return

    ratings = [int(f["rating"]) for f in feedback if f.get("rating")]
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Registered users", len(users))
    c2.metric("Active in last 7 days", sum(1 for u in users if _within_days(u["last_login"], 7)))
    c3.metric("Total logins", int(stats.get("logins", 0)))
    c4.metric("Guest sessions", int(stats.get("guest_sessions", 0)))
    c5, c6, c7 = st.columns(3)
    c5.metric("Feedback received", len(feedback))
    c6.metric("Average rating", f"{sum(ratings) / len(ratings):.1f} / 5" if ratings else "-")
    c7.metric("Live searches used", int(stats.get("live_searches", 0)))

    st.subheader("📝 Feedback")
    if feedback:
        df = pd.DataFrame(feedback).drop(columns=["id"])
        st.dataframe(df, hide_index=True)
        st.download_button("⬇️ Download feedback (CSV)", df.to_csv(index=False),
                           file_name="feedback.csv", mime="text/csv")
    else:
        st.info("No feedback yet.")

    st.subheader("👥 Users")
    if users:
        udf = pd.DataFrame(users)
        st.dataframe(udf, hide_index=True)
        st.download_button("⬇️ Download users (CSV)", udf.to_csv(index=False),
                           file_name="users.csv", mime="text/csv")
    else:
        st.info("No users yet.")
