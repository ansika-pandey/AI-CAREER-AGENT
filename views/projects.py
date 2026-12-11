"""projects.py - portfolio project ideas, with download and share."""
import streamlit as st

from core import share
from core.ai import pick_list, safe
from core.prompts import projects_prompt
from core.state import need


def _text(v):
    return ", ".join(str(x) for x in v) if isinstance(v, list) else str(v or "")


def _export_panel(projects):
    st.divider()
    st.subheader("📤 Download or share your projects")
    prof = st.session_state.profile or {}
    name = prof.get("name") or "a student"
    target = st.session_state.target
    slug = share.slug(target)
    c1, c2 = st.columns(2)
    c1.download_button("⬇️ Download (Markdown)", share.projects_markdown(name, target, projects),
                       file_name=f"projects-{slug}.md", mime="text/markdown")
    c2.download_button("🖨️ Download printable page (HTML)", share.projects_html(name, target, projects),
                       file_name=f"projects-{slug}.html", mime="text/html")
    st.caption("Open the HTML file in your browser and press Ctrl+P → Save as PDF.")
    text = share.projects_share_text(target, projects)
    b1, b2 = st.columns(2)
    b1.link_button("💬 Share on WhatsApp", share.whatsapp_url(text))
    b2.link_button("✉️ Share by email", share.mailto_url(f"Projects for {target}", text))


def render():
    st.header("🛠️ Project recommendations")
    if not need("profile", "target"):
        return
    label = "Regenerate projects" if st.session_state.projects else "Suggest projects"
    if st.button(label, type="primary"):
        data = safe(projects_prompt())
        if data:
            items = [p for p in pick_list(data, "projects") if isinstance(p, dict)]
            if items:
                st.session_state.projects = items
            else:
                st.error("The AI sent no projects this time. Please click again.")
    projects = [p for p in (st.session_state.projects or []) if isinstance(p, dict)]
    for p in projects:
        with st.expander(f"{p.get('title') or 'Project'}  ({p.get('level', '')})", expanded=True):
            st.write(p.get("description", ""))
            st.write("**Skills:** " + _text(p.get("skills_used")))
            steps = p.get("steps") or []
            if isinstance(steps, str):
                steps = [steps]
            for n, s in enumerate(steps, 1):
                st.write(f"{n}. {s}")
            if p.get("portfolio_tip"):
                st.success("Portfolio tip: " + str(p["portfolio_tip"]))
    if projects:
        _export_panel(projects)
