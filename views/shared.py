"""shared.py - the public, read-only page opened from a share link (?share=ID)."""
import streamlit as st

from core import share, storage


def render(share_id):
    data = storage.get_share(str(share_id))
    if not data or "phases" not in data:
        st.error("This share link is invalid or no longer available.")
        return
    st.title(f"🧭 Roadmap to {data.get('target', 'your goal')}")
    st.caption(f"Shared by {data.get('name', 'a student')} · made with CareerCompass AI")
    for i, ph in enumerate(data["phases"]):
        with st.expander(f"{ph['period']} - {ph['focus']}", expanded=(i == 0)):
            for t in ph["tasks"]:
                st.write("- " + t)
            st.caption("🎯 Milestone: " + ph["milestone"])
    st.divider()
    base = share.base_url()
    if base:
        st.link_button("Build my own roadmap", base)
