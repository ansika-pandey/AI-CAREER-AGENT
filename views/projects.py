"""projects.py - practical activities for the chosen career, with download and share."""
import streamlit as st

from core import kb, nav, share
from core.ai import pick_list, safe
from core.prompts import projects_prompt
from core.state import need, plan_selector


def _text(v):
    return ", ".join(str(x) for x in v) if isinstance(v, list) else str(v or "")


def _export_panel(cid, projects):
    st.divider()
    st.subheader("📥 Download or share")
    prof = st.session_state.profile or {}
    name = prof.get("name") or "a student"
    title = kb.career(cid)["title"]
    slug = share.slug(title)
    c1, c2 = st.columns(2)
    c1.download_button("⬇️ Download (Markdown)", share.projects_markdown(name, title, projects),
                       file_name=f"projects-{slug}.md", mime="text/markdown")
    c2.download_button("🖨️ Printable page", share.projects_html(name, title, projects),
                       file_name=f"projects-{slug}.html", mime="text/html")
    text = share.projects_share_text(title, projects)
    b1, b2 = st.columns(2)
    b1.link_button("💬 Share on WhatsApp", share.whatsapp_url(text))
    b2.link_button("✉️ Share by email", share.mailto_url(f"Activities for {title}", text))


def render():
    st.caption(nav.step_text(nav.P_PROJECTS))
    st.header("🛠️ Practical projects")
    if not need("profile", "main"):
        return
    cid = plan_selector("projects")
    career = kb.career(cid)
    have = st.session_state.projects.get(cid)
    if st.button("Regenerate projects" if have else "Suggest projects", type="primary"):
        data = safe(projects_prompt(career))
        items = [p for p in pick_list(data, "projects") if isinstance(p, dict)] if data else []
        if items:
            st.session_state.projects[cid] = items
            st.rerun()
        elif data:
            st.error("The AI sent no projects this time. Please click again.")
    projects = [p for p in (st.session_state.projects.get(cid) or []) if isinstance(p, dict)]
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
                st.success("Why it helps: " + str(p["portfolio_tip"]))
    if projects:
        _export_panel(cid, projects)
    nav.next_button(nav.P_PROJECTS)
