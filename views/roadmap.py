"""roadmap.py - personalised roadmap with any number of weeks and hours, PDF download and sharing."""
import streamlit as st

from core import kb, nav, pdfgen, share, storage
from core.planner import build_roadmap
from core.state import need, plan_selector


def _checklist(cid, rm):
    done = st.session_state.done.setdefault(cid, {})
    for i, ph in enumerate(rm["phases"]):
        with st.expander(f"{ph['period']} - {ph['focus']}", expanded=(i == 0)):
            for j, t in enumerate(ph["tasks"]):
                key = f"p{i}t{j}"
                done[key] = st.checkbox(t, value=done.get(key, False), key=f"cb_{cid}_{key}")
            st.caption("🎯 Milestone: " + ph["milestone"])


def _share_panel(cid, rm):
    st.divider()
    st.subheader("📥 Download or share")
    prof = st.session_state.profile or {}
    name = prof.get("name") or "a student"
    title = kb.career(cid)["title"]
    slug = share.slug(title)
    all_text = " ".join([title] + [p["focus"] + " " + " ".join(p["tasks"]) + p["milestone"] for p in rm["phases"]])
    c1, c2 = st.columns(2)
    if pdfgen.is_latin(all_text):
        c1.download_button("⬇️ Download PDF", pdfgen.roadmap_pdf(name, title, rm), file_name=f"roadmap-{slug}.pdf",
                           mime="application/pdf", type="primary")
    else:
        c1.info("For Hindi or Marathi, use the printable page: open it and choose Print → Save as PDF.")
    c2.download_button("🖨️ Printable page (any language)", share.roadmap_html(name, title, rm),
                       file_name=f"roadmap-{slug}.html", mime="text/html")

    if st.button("🔗 Create a share link for family or a mentor"):
        try:
            sid = storage.create_share({"name": name, "target": title, "phases": rm["phases"]})
            base = share.base_url()
            st.session_state.share_link = f"{base}/?share={sid}" if base else f"?share={sid}"
        except Exception as e:
            st.error(f"Could not create the link: {e}")
    link = st.session_state.get("share_link") or ""
    if link:
        st.write("Anyone with this link can **view** (not edit) this roadmap:")
        st.code(link)
    text = share.share_text(title, rm, link)
    b1, b2 = st.columns(2)
    b1.link_button("💬 Share on WhatsApp", share.whatsapp_url(text))
    b2.link_button("✉️ Share by email", share.mailto_url(f"My roadmap to become {title}", text))


def render():
    st.caption(nav.step_text(nav.P_ROADMAP))
    st.header("🗺️ Your roadmap")
    if not need("profile", "main", "gaps"):
        return
    cid = plan_selector("roadmap")
    career = kb.career(cid)
    prior = st.session_state.roadmaps.get(cid) or {}
    st.write("Choose as many weeks and hours as you want. The plan fits your time.")
    c1, c2 = st.columns(2)
    hours = c1.number_input("Hours per week", min_value=1, value=int(prior.get("hours", 10)), step=1)
    weeks = c2.number_input("Number of weeks", min_value=1, value=int(prior.get("weeks", 12)), step=1)
    if hours > 100:
        st.warning("That is more than 14 hours every day. Make sure it is realistic for you.")
    if weeks > 260:
        st.warning("That is more than 5 years. You can re-plan any time from the Progress page.")
    if st.button("Make my roadmap", type="primary"):
        data = build_roadmap(career, int(weeks), int(hours))
        if data:
            st.session_state.roadmaps[cid] = data
            st.session_state.done[cid] = {}
            st.session_state.share_link = None
            st.rerun()
    rm = st.session_state.roadmaps.get(cid)
    if rm:
        st.caption(f"{rm.get('weeks', '')} weeks · {rm.get('hours', '')} hours per week. Tick tasks as you finish them.")
        _checklist(cid, rm)
        _share_panel(cid, rm)
        st.caption("Exam dates, fees and cutoffs change. Check the official website before you apply.")
        nav.next_button(nav.P_ROADMAP)
