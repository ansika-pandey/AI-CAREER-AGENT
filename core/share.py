"""
share.py - turns a roadmap into a downloadable file or a share message.
"""
import html
import os
import re
from urllib.parse import quote


def slug(text):
    return re.sub(r"[^a-z0-9]+", "-", (text or "roadmap").lower()).strip("-") or "roadmap"


def base_url():
    """The public address of the app (used to build share links)."""
    env = os.getenv("APP_URL", "").strip().rstrip("/")
    if env:
        return env
    try:
        import streamlit as st
        host = st.context.headers.get("Host")
        if host:
            scheme = "http" if host.startswith(("localhost", "127.")) else "https"
            return f"{scheme}://{host}"
    except Exception:
        pass
    return ""


def roadmap_markdown(name, target, rm):
    lines = [f"# Learning roadmap: {target}", f"_Prepared for {name} with CareerCompass AI_", ""]
    for ph in rm["phases"]:
        lines.append(f"## {ph['period']} - {ph['focus']}")
        lines += [f"- [ ] {t}" for t in ph["tasks"]]
        lines += ["", f"**Milestone:** {ph['milestone']}", ""]
    return "\n".join(lines)


def roadmap_html(name, target, rm):
    e = html.escape
    parts = []
    for ph in rm["phases"]:
        tasks = "".join(f"<li>{e(t)}</li>" for t in ph["tasks"])
        parts.append(
            f"<section><h2>{e(ph['period'])} &mdash; {e(ph['focus'])}</h2><ul>{tasks}</ul>"
            f"<p class='ms'>&#127919; Milestone: {e(ph['milestone'])}</p></section>")
    return f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<title>Roadmap: {e(target)}</title>
<style>
 body{{font-family:Arial,Helvetica,sans-serif;max-width:760px;margin:30px auto;padding:0 16px;color:#222}}
 h1{{margin-bottom:0}} .sub{{color:#666;margin-top:4px}}
 section{{border:1px solid #ddd;border-radius:10px;padding:8px 18px;margin:16px 0;page-break-inside:avoid}}
 h2{{font-size:18px;color:#0b5ed7}} li{{margin:6px 0}} .ms{{font-weight:bold}}
 @media print{{.hint{{display:none}}}}
</style></head><body>
<h1>Learning roadmap: {e(target)}</h1>
<p class="sub">Prepared for {e(name)} with CareerCompass AI</p>
<p class="hint">Tip: press Ctrl+P and choose "Save as PDF".</p>
{''.join(parts)}
</body></html>"""


def share_text(target, rm, link=""):
    lines = [f"My learning roadmap to become {target}", ""]
    for ph in rm["phases"]:
        lines.append(f"- {ph['period']}: {ph['focus']}")
    if link:
        lines += ["", f"Full plan: {link}"]
    lines += ["", "Made with CareerCompass AI"]
    return "\n".join(lines)


def whatsapp_url(text):
    return "https://wa.me/?text=" + quote(text)


def mailto_url(subject, body):
    return "mailto:?subject=" + quote(subject) + "&body=" + quote(body)


# ---------------------------------------------------------------- projects
def projects_markdown(name, target, projects):
    lines = [f"# Portfolio projects for: {target}", f"_Prepared for {name} with CareerCompass AI_", ""]
    for p in projects:
        skills = p.get("skills_used")
        skills = ", ".join(str(x) for x in skills) if isinstance(skills, list) else str(skills or "")
        lines += [f"## {p.get('title', 'Project')} ({p.get('level', '')})", str(p.get("description", "")), "",
                  f"**Skills:** {skills}", "", "**Steps:**"]
        steps = p.get("steps") or []
        if isinstance(steps, str):
            steps = [steps]
        lines += [f"{i}. {s}" for i, s in enumerate(steps, 1)]
        if p.get("portfolio_tip"):
            lines += ["", f"**Portfolio tip:** {p['portfolio_tip']}"]
        lines.append("")
    return "\n".join(lines)


def projects_html(name, target, projects):
    e = html.escape
    parts = []
    for p in projects:
        skills = p.get("skills_used")
        skills = ", ".join(str(x) for x in skills) if isinstance(skills, list) else str(skills or "")
        steps = p.get("steps") or []
        if isinstance(steps, str):
            steps = [steps]
        items = "".join(f"<li>{e(str(s))}</li>" for s in steps)
        tip = f"<p class='ms'>&#128161; {e(str(p['portfolio_tip']))}</p>" if p.get("portfolio_tip") else ""
        parts.append(
            f"<section><h2>{e(str(p.get('title', 'Project')))} <small>({e(str(p.get('level', '')))})</small></h2>"
            f"<p>{e(str(p.get('description', '')))}</p><p><b>Skills:</b> {e(skills)}</p>"
            f"<ol>{items}</ol>{tip}</section>")
    return f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<title>Projects: {e(target)}</title>
<style>
 body{{font-family:Arial,Helvetica,sans-serif;max-width:760px;margin:30px auto;padding:0 16px;color:#222}}
 .sub{{color:#666;margin-top:4px}} small{{color:#666;font-weight:normal}}
 section{{border:1px solid #ddd;border-radius:10px;padding:8px 18px;margin:16px 0;page-break-inside:avoid}}
 h2{{font-size:18px;color:#0b5ed7}} li{{margin:6px 0}} .ms{{font-weight:bold}}
 @media print{{.hint{{display:none}}}}
</style></head><body>
<h1>Portfolio projects: {e(target)}</h1>
<p class="sub">Prepared for {e(name)} with CareerCompass AI</p>
<p class="hint">Tip: press Ctrl+P and choose "Save as PDF".</p>
{''.join(parts)}
</body></html>"""


def projects_share_text(target, projects):
    lines = [f"Portfolio projects I plan to build for {target}", ""]
    lines += [f"- {p.get('title', 'Project')} ({p.get('level', '')})" for p in projects]
    lines += ["", "Made with CareerCompass AI"]
    return "\n".join(lines)
