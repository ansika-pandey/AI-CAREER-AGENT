"""
kb.py - the curated knowledge base (data/kb.json) and the matching logic.

The knowledge base holds STABLE facts: which exams exist, who can apply, what careers
need which skills, which free platforms exist. Things that change (notification dates,
vacancies, cutoffs, courses) are never stored here - they are fetched live (see rag.py).
"""
import json
import os

_PATH = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data", "kb.json")
_kb = None


def kb():
    global _kb
    if _kb is None:
        with open(_PATH, "r", encoding="utf-8") as f:
            _kb = json.load(f)
        _kb["_exam_by_id"] = {e["id"]: e for e in _kb["exams"]}
        _kb["_career_by_id"] = {c["id"]: c for c in _kb["careers"]}
        links = {}
        for c in _kb["careers"]:
            for r in c["routes"]:
                links.setdefault(r, set()).update(c["interests"])
        _kb["_exam_interests"] = {k: sorted(v) for k, v in links.items()}
    return _kb


def meta():
    return kb()["meta"]


def interests():
    return kb()["interests"]


def skills():
    return kb()["skills"]


def resources():
    return kb()["resources"]


def domains(kind="official"):
    return list(kb()["domains"][kind])


def exam(eid):
    return kb()["_exam_by_id"].get(eid)


def career(cid):
    return kb()["_career_by_id"].get(cid)


# ------------------------------------------------------------------ profile options
STAGES = [
    ("10th pass", "10th"),
    ("Studying in 11th or 12th", "12th"),
    ("12th pass", "12th"),
    ("Diploma or ITI pass", "diploma"),
    ("Pursuing a bachelor's degree", "graduate"),
    ("Bachelor's degree completed", "graduate"),
    ("Master's degree or higher", "graduate"),
]
STREAMS_12 = [
    ("Science with Maths (PCM)", "pcm"),
    ("Science with Biology (PCB)", "pcb"),
    ("Commerce", "commerce"),
    ("Arts / Humanities", "arts"),
    ("Vocational / other", "vocational"),
]
STREAMS_PLAN = [("Not decided yet", "")] + STREAMS_12
DIPLOMA_FIELDS = [
    ("Engineering diploma (civil, mechanical, electrical, computer...)", "pcm"),
    ("ITI trade (electrician, fitter, welder, COPA...)", "vocational"),
    ("Pharmacy or health diploma", "pcb"),
    ("Other diploma", "vocational"),
]
DEGREE_FIELDS = [
    ("Engineering / Technology (B.Tech, B.E.)", "pcm"),
    ("Science - Physics, Chemistry, Maths, Computers", "pcm"),
    ("Science - Biology, Life sciences", "pcb"),
    ("Medical, Pharmacy or Allied health", "pcb"),
    ("Agriculture or Veterinary", "pcb"),
    ("Commerce / Management (B.Com, BBA)", "commerce"),
    ("Arts / Humanities / Law", "arts"),
    ("Computer applications (BCA)", "pcm"),
    ("Other", "vocational"),
]
GOALS = ["Study further (college or course)", "Government job", "Private job",
         "Start my own work or business", "Not sure yet"]
MARKS = ["Prefer not to say", "Below 50%", "50 to 60%", "60 to 75%", "Above 75%"]
LANGUAGES = ["English", "हिन्दी (Hindi)", "मराठी (Marathi)"]

_RANK = {"10th": 1, "12th": 2, "diploma": 2, "graduate": 3}


def level_of_stage(stage):
    return dict(STAGES).get(stage, "12th")


def streams_of_profile(profile):
    s = profile.get("stream")
    return [s] if s else []


def level_ok(min_level, student_level):
    """Can a student at student_level start something that needs min_level?"""
    if min_level == "diploma":
        return student_level in ("diploma", "graduate")
    return _RANK.get(student_level, 2) >= _RANK.get(min_level, 1)


def fields_ok(item_fields, streams):
    if "any" in item_fields or not streams:
        return True
    return bool(set(item_fields) & set(streams))


# ------------------------------------------------------------------ careers
def _score(c, profile):
    sel = set(profile.get("interests", []))
    score = 3.0 * len(sel & set(c["interests"]))
    streams = set(streams_of_profile(profile))
    if streams and "any" not in c["fields"] and streams & set(c["fields"]):
        score += 1.0
    goal = profile.get("goal", "")
    if goal.startswith("Study") and c["kind"] == "study":
        score += 1
    elif goal.startswith("Government") and c["group"] in ("Government job", "Defence & uniformed services"):
        score += 1
    elif goal.startswith("Private") and c["group"] == "Private sector job":
        score += 1
    elif goal.startswith("Start") and c["kind"] == "business":
        score += 1.5
    known = set(profile.get("skills_confident", [])) | set(profile.get("skills_little", []))
    score += 0.5 * len(known & {s["skill"] for s in c["skills"]})
    return score


def match_label(score):
    if score >= 6:
        return "Great match"
    if score >= 3:
        return "Good match"
    return "Also possible"


def rank_careers(profile):
    """All careers that fit the student's stream, best match first."""
    level = profile.get("level", "12th")
    streams = streams_of_profile(profile)
    out = []
    for c in kb()["careers"]:
        if not fields_ok(c["fields"], streams):
            continue
        s = _score(c, profile)
        item = dict(c)
        item.update(score=s, match=match_label(s), now=level_ok(c["level"], level))
        out.append(item)
    out.sort(key=lambda x: (not x["now"], -x["score"], x["title"]))
    return out


# ------------------------------------------------------------------ exams
def exams_for(profile, kinds, include_later=False, only_interests=False):
    level = profile.get("level", "12th")
    streams = streams_of_profile(profile)
    sel = set(profile.get("interests", []))
    out = []
    for e in kb()["exams"]:
        if e["kind"] not in kinds or not fields_ok(e["fields"], streams):
            continue
        now = level_ok(e["level"], level)
        if not now and not include_later:
            continue
        if only_interests and sel:
            linked = set(kb()["_exam_interests"].get(e["id"], []))
            if linked and not (linked & sel):
                continue
        item = dict(e)
        item["now"] = now
        out.append(item)
    out.sort(key=lambda x: (not x["now"], x["name"]))
    return out


def route_exams(career_obj):
    return [exam(r) for r in career_obj["routes"] if exam(r)]


# ------------------------------------------------------------------ skills and gaps
def skill_levels(profile, quiz_results):
    """0-5 level per skill: confident=3, little=1, then quiz results override."""
    levels = {}
    for s in profile.get("skills_little", []):
        levels[s] = 1
    for s in profile.get("skills_confident", []):
        levels[s] = 3
    for s, r in (quiz_results or {}).items():
        levels[s] = int(r.get("level", 0))
    return levels


def gap_rows(career_obj, levels):
    return [{"skill": s["skill"], "current": int(levels.get(s["skill"], 0)), "required": int(s["required"])}
            for s in career_obj["skills"]]


def career_brief(c):
    """Plain-text description of a career for AI prompts."""
    exams = [f"- {e['name']} ({e['body']}): {e['what']} Eligibility: {e['eligibility']}" for e in route_exams(c)]
    return (f"Career: {c['title']} ({c['group']}). {c['blurb']}\n"
            f"Needs at least: {c['level']} level education. Entry routes:\n" + ("\n".join(exams) or "- direct training / experience"))


def resources_text():
    return "\n".join(f"- {r['name']} ({r['url']}): {r['use']}" for r in resources())
