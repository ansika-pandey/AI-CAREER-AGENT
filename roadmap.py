"""roadmap.py - personalised roadmap, task checklist, download and share."""
import streamlit as st

from core import share, storage
from core.planner import build_roadmap
from core.state import need


def checklist(rm):
    for i, ph in enumerate(rm["phases"]):
        with st.expander(f"{ph['period']} - {ph['focus']}", expanded=(i == 0)):
            for j, t in enumerate(ph["tasks"]):
                key = f"p{i}t{j}"
                st.session_state.done[key] = st.checkbox(
                    t, value=st.session_state.done.get(key, False), key="cb_" + key)
            st.caption("🎯 Milestone: " + ph["milestone"])


def share_panel(rm):
    st.divider()
    st.subheader("📤 Download or share your roadmap")
    prof = st.session_state.profile or {}
    name = prof.get("name") or "a student"
    target = st.session_state.target
    slug = share.slug(target)

    c1, c2 = st.columns(2)
    c1.download_button("⬇️ Download (Markdown)", share.roadmap_markdown(name, target, rm),
                       file_name=f"roadmap-{slug}.md", mime="text/markdown")
    c2.download_button("🖨️ Download printable page (HTML)", share.roadmap_html(name, target, rm),
                       file_name=f"roadmap-{slug}.html", mime="text/html")
    st.caption("Open the HTML file in your browser and press Ctrl+P → Save as PDF.")

    if st.button("🔗 Create a public share link"):
        try:
            sid = storage.create_share({"name": name, "target": target, "phases": rm["phases"]})
            base = share.base_url()
            st.session_state.share_link = f"{base}/?share={sid}" if base else f"?share={sid}"
        except Exception as e:
            st.error(f"Could not create the link: {e}")

    link = st.session_state.get("share_link") or ""
    if link:
        st.write("Anyone with this link can **view** (not edit) this roadmap:")
        st.code(link)
    text = share.share_text(target, rm, link)
    b1, b2 = st.columns(2)
    b1.link_button("💬 Share on WhatsApp", share.whatsapp_url(text))
    b2.link_button("✉️ Share by email", share.mailto_url(f"My roadmap to become {target}", text))
    if not link:
        st.caption("Create a share link first if you want the message to include a link to the full plan.")


def render():
    st.header("🗺️ Personalised roadmap")
    if not need("profile", "target", "gaps"):
        return
    c1, c2 = st.columns(2)
    hours = c1.slider("Hours per week", 2, 40, 10)
    weeks = c2.slider("Target timeline (weeks)", 2, 24, 12)
    if st.button("Generate roadmap", type="primary"):
        data = build_roadmap(weeks, hours)
        if data:
            st.session_state.roadmap = data
            st.session_state.done = {}
            st.session_state.share_link = None
    rm = st.session_state.roadmap
    if rm:
        checklist(rm)
        share_panel(rm)
