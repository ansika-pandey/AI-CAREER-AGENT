"""careers.py - ALL career options that fit the student; they choose 1 main and up to 2 optional."""
import streamlit as st

from core import kb, nav
from core.ai import safe
from core.prompts import fit_prompt
from core.state import need, picked_ids


def _label(c):
    return f"{c['title']}  ·  {c['group']}"


def _card(c):
    with st.container(border=True):
        st.markdown(f"**{c['title']}**")
        st.caption(f"{c['group']}  ·  {c['match']}")
        st.write(c["blurb"])


def render():
    st.caption(nav.step_text(nav.P_CAREERS))
    st.header("🎯 Your career options")
    if not need("profile"):
        return
    prof = st.session_state.profile
    ranked = kb.rank_careers(prof)
    now = [c for c in ranked if c["now"]]
    later = [c for c in ranked if not c["now"]]
    picks = st.session_state.picks

    st.write(f"We found **{len(now)} options you can start now** and {len(later)} for later. "
             "Pick **1 main choice** and up to **2 optional choices** as backup.")

    st.subheader("⭐ Best matches")
    for c in now[:6]:
        _card(c)
    with st.expander(f"See all {len(now)} options you can start now"):
        groups = {}
        for c in now:
            groups.setdefault(c["group"], []).append(c)
        for g, items in groups.items():
            st.markdown(f"**{g}**")
            for c in items:
                st.write(f"- {c['title']}: {c['blurb']}")
    if later:
        with st.expander(f"Options for later, after more study ({len(later)})"):
            for c in later:
                st.write(f"- {c['title']} ({c['group']}): {c['blurb']}")

    st.subheader("✅ Make your choice")
    all_c = now + later
    ids = [c["id"] for c in all_c]
    by_id = {c["id"]: c for c in all_c}
    main_default = picks.get("main") if picks.get("main") in ids else ids[0]
    main = st.selectbox("Main choice (type to search)", ids, index=ids.index(main_default),
                        format_func=lambda i: _label(by_id[i]), key="pick_main")
    rest = [i for i in ids if i != main]
    opt_default = [i for i in picks.get("optional", []) if i in rest][:2]
    optional = st.multiselect("Optional choices (up to 2)", rest, default=opt_default, max_selections=2,
                              format_func=lambda i: _label(by_id[i]), key="pick_optional")
    if by_id[main] and not by_id[main]["now"]:
        st.info("Your main choice needs more study first. The roadmap will start with the steps to get there.")

    if st.button("Save my choices", type="primary"):
        st.session_state.picks = {"main": main, "optional": optional[:2]}
        st.session_state["active"] = main
        chosen = [by_id[i] for i in [main] + optional[:2]]
        data = safe(fit_prompt(chosen), msg="Finding why these suit you...")
        notes = (data or {}).get("notes", {}) if isinstance(data, dict) else {}
        st.session_state.fit_notes = {k: str(v) for k, v in notes.items() if k in by_id}
        st.rerun()

    ids_saved = picked_ids()
    if ids_saved:
        st.success("Your plan is saved.")
        for pid in ids_saved:
            c = kb.career(pid)
            st.markdown(f"**{'Main' if pid == picks.get('main') else 'Optional'}: {c['title']}**")
            note = st.session_state.fit_notes.get(pid)
            if note:
                st.write(note)
        nav.next_button(nav.P_CAREERS, label="Next step: See your skill gaps →")
        if any((kb.career(p) or {}).get("kind") == "study" for p in ids_saved):
            st.button("Optional: check college cutoffs 🏫", on_click=nav.go, args=(nav.P_COLLEGES,), key="to_colleges")
