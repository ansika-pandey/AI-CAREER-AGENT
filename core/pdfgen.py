"""
pdfgen.py - makes a PDF of the roadmap (English/Latin text).

Hindi and Marathi need special fonts and shaping that a basic PDF library cannot do, so for
those languages the app offers a printable web page (Ctrl+P -> Save as PDF) instead.
"""
import io
from xml.sax.saxutils import escape

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.platypus import HRFlowable, Paragraph, SimpleDocTemplate, Spacer

_REPLACE = {"\u2018": "'", "\u2019": "'", "\u201c": '"', "\u201d": '"', "\u2013": "-", "\u2014": "-",
            "\u2022": "-", "\u2192": "->", "\u2026": "...", "\u00a0": " "}


def _clean(text):
    text = str(text or "")
    for k, v in _REPLACE.items():
        text = text.replace(k, v)
    return escape(text.encode("latin-1", "replace").decode("latin-1"))


def is_latin(text):
    """True if the text can be shown with the built-in PDF fonts."""
    try:
        str(text or "").translate({ord(k): v for k, v in _REPLACE.items()}).encode("latin-1")
        return True
    except UnicodeEncodeError:
        return False


def roadmap_pdf(name, career_title, rm, footer="Dates, vacancies and cutoffs change. Always confirm on the official website."):
    buf = io.BytesIO()
    doc = SimpleDocTemplate(buf, pagesize=A4, leftMargin=18 * mm, rightMargin=18 * mm,
                            topMargin=16 * mm, bottomMargin=16 * mm,
                            title=f"Roadmap: {career_title}", author="CareerCompass AI")
    ss = getSampleStyleSheet()
    title = ParagraphStyle("t", parent=ss["Title"], fontSize=20, textColor=colors.HexColor("#0b5ed7"), spaceAfter=4)
    sub = ParagraphStyle("s", parent=ss["Normal"], textColor=colors.HexColor("#666666"), spaceAfter=10)
    h = ParagraphStyle("h", parent=ss["Heading2"], fontSize=13, textColor=colors.HexColor("#0b5ed7"), spaceBefore=10, spaceAfter=3)
    body = ParagraphStyle("b", parent=ss["Normal"], fontSize=10.5, leading=14, leftIndent=10, bulletIndent=0, spaceAfter=2)
    ms = ParagraphStyle("m", parent=ss["Normal"], fontSize=10.5, leading=14, leftIndent=10, spaceBefore=3,
                        textColor=colors.HexColor("#0a5a25"))
    note = ParagraphStyle("n", parent=ss["Normal"], fontSize=8.5, textColor=colors.HexColor("#777777"), spaceBefore=14)
    story = [Paragraph(_clean(f"Learning roadmap: {career_title}"), title),
             Paragraph(_clean(f"Prepared for {name} with CareerCompass AI"), sub),
             HRFlowable(width="100%", color=colors.HexColor("#cccccc"))]
    for ph in rm["phases"]:
        story.append(Paragraph(_clean(f"{ph['period']} - {ph['focus']}"), h))
        for t in ph["tasks"]:
            story.append(Paragraph(_clean(t), body, bulletText="-"))
        story.append(Paragraph(_clean("Milestone: " + ph["milestone"]), ms))
    story += [Spacer(1, 6), Paragraph(_clean(footer), note)]
    doc.build(story)
    return buf.getvalue()
