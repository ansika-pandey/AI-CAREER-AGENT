import json
import os
import time
from concurrent.futures import ThreadPoolExecutor

import pandas as pd
import streamlit as st
from dotenv import load_dotenv
from groq import Groq

load_dotenv(override=True)


st.set_page_config(
    page_title="CareerCompass AI",
    page_icon="🧭",
    layout="wide"
)

# Groq model
MODEL = "openai/gpt-oss-20b"

SKILLS = [
    "Python", "Java", "C/C++", "JavaScript", "HTML/CSS", "React", "Node.js",
    "SQL", "Git", "Data Structures", "Statistics", "Linear Algebra",
    "Machine Learning", "Deep Learning", "Cloud (AWS/Azure)", "Linux",
    "Docker", "Cybersecurity basics",
]

# ---------- API setup ----------
API_KEY = os.getenv("GROQ_API_KEY")

if not API_KEY:
    st.error("GROQ_API_KEY not found. Please check your .env file.")
    st.stop()

client = Groq(api_key=API_KEY)


def ask_ai(prompt, as_json=False):
    """Send requests to Groq and return the AI response."""

    try:
        kwargs = {
            "model": MODEL,
            "messages": [
                {
                    "role": "user",
                    "content": prompt
                }
            ],
            "max_completion_tokens": 3000,
        }

        if as_json:
            kwargs["response_format"] = {"type": "json_object"}

        response = client.chat.completions.create(**kwargs)

        text = (response.choices[0].message.content or "").strip()

        if not text:
            raise ValueError("The AI returned an empty response.")

        if as_json:
            if text.startswith("```"):
                text = text.strip("`").removeprefix("json").strip()
            return json.loads(text)

        return text

    except Exception as e:
        raise RuntimeError(f"Groq API error: {e}") from e


@st.cache_resource
def get_store():
    return {}                                     # remembers answers (for speed)


def cached_call(store, prompt, as_json):
    key = (prompt, as_json)
    if key in store:
        return store[key]
    value = ask_ai(prompt, as_json)
    store[key] = value
    return value


def run_parallel(jobs, msg="AI is thinking..."):
    """jobs = {name: (prompt, as_json)}. Runs all at the same time."""
    store = get_store()
    results = {}
    start = time.time()
    with st.spinner(msg):
        with ThreadPoolExecutor(max_workers=len(jobs)) as ex:
            futures = {n: ex.submit(cached_call, store, p, j) for n, (p, j) in jobs.items()}
            for name, f in futures.items():
                try:
                    results[name] = f.result()
                except Exception as e:
                    results[name] = None
                    st.error(f"AI error ({name}): {e}. Wait a few seconds and click again.")
    st.session_state["last_call"] = f"{time.time() - start:.1f}s"
    return results


def safe(prompt, as_json=True, msg="AI is thinking..."):
    return run_parallel({"main": (prompt, as_json)}, msg)["main"]


# ---------- Session state ----------
defaults = {"profile": None, "careers": None, "target": None, "gaps": None,
            "roadmap": None, "projects": None, "questions": None, "done": {}, "chat": []}
for k, v in defaults.items():
    if k not in st.session_state:
        st.session_state[k] = v


def profile_text():
    p = st.session_state.profile
    skills = ", ".join(f"{s} (level {l}/5)" for s, l in p["skills"].items()) or "none"
    return (f"Education: {p['education']}, {p['year']} year. Interests: {p['interests']}. "
            f"Skills: {skills}. Career goal: {p['goal']}.")


def need(*keys):
    names = {"profile": "Profile", "target": "Career Paths (choose a target role)",
             "gaps": "Skill Gaps", "roadmap": "Roadmap"}
    for k in keys:
        if not st.session_state[k]:
            st.warning(f"Please complete **{names[k]}** first.")
            return False
    return True


# ---------- Prompt builders ----------
def gaps_prompt():
    return ("You are a technical mentor.\nStudent profile: " + profile_text() + "\n"
            "Target role: " + st.session_state.target + "\n"
            "List the 6 to 8 most important skills for this role. For each give the student's "
            "current level (0-5, use 0 if they lack it) and the level required for an entry-level job (0-5). "
            'Return ONLY JSON: {"summary":"","gaps":[{"skill":"","current":0,"required":0,"reason":""}]}')


def projects_prompt():
    return ("Student profile: " + profile_text() + "\nTarget role: " + st.session_state.target + "\n"
            "Suggest 3 portfolio projects (one beginner, one intermediate, one advanced) that fit "
            "the student's current level. "
            'Return ONLY JSON: {"projects":[{"title":"","level":"","description":"",'
            '"skills_used":[""],"steps":[""],"portfolio_tip":""}]}')


def questions_prompt():
    return ("Target role: " + st.session_state.target + "\nStudent: " + profile_text() + "\n"
            "Give 6 interview questions (mix of technical and HR) for a fresher, each with a short hint. "
            'Return ONLY JSON: {"questions":[{"q":"","hint":""}]}')


THEMES = ["Foundations: close the biggest skill gaps and build core fundamentals",
          "Core skills: deepen the main skills needed for the role",
          "Applied practice: apply skills through hands-on exercises and mini projects",
          "Portfolio and job readiness: capstone project, resume, interview preparation"]


def roadmap_jobs(weeks, hours, extra=""):
    """Splits the plan into up to 4 phases that are written at the same time."""
    n = min(4, weeks)
    base, rest = divmod(weeks, n)
    jobs, start = {}, 1
    for i in range(n):
        length = base + (1 if i < rest else 0)
        end = start + length - 1
        theme = THEMES[round(i * 3 / max(n - 1, 1))]
        prompt = (
            "You are a learning-path designer.\nStudent profile: " + profile_text() + "\n"
            "Target role: " + st.session_state.target + "\n"
            "Skill gaps: " + json.dumps(st.session_state.gaps["gaps"]) + "\n"
            + extra +
            f"The student studies {hours} hours per week. The full plan has {weeks} weeks and is split "
            f"into {n} phases written separately. You are writing ONLY phase {i + 1} of {n}: "
            f"Weeks {start}-{end}. Phase theme: {theme}. "
            "Cover only this phase's theme and do not repeat topics that belong to other phases. "
            "Give 3-5 concrete tasks (name a real free resource where possible and the estimated hours), "
            f"fitting within {hours * length} total hours, and one milestone. "
            f'Return ONLY JSON: {{"period":"Weeks {start}-{end}","focus":"","tasks":[""],"milestone":""}}'
        )
        jobs[f"phase{i}"] = (prompt, True)
        start = end + 1
    return jobs


def build_roadmap(weeks, hours, extra="", msg="Building your roadmap..."):
    jobs = roadmap_jobs(weeks, hours, extra)
    res = run_parallel(jobs, msg)
    phases = [res[name] for name in jobs]
    if any(p is None for p in phases):
        return None
    return {"phases": phases}


# ---------- Sidebar navigation ----------
st.sidebar.title("🧭 CareerCompass AI")
st.sidebar.caption("Last AI call: " + st.session_state.get("last_call", "none yet"))
pages = ["1. Profile", "2. Career Paths", "3. Skill Gaps", "4. Roadmap",
         "5. Projects", "6. Progress", "7. Interview Prep", "8. AI Coach"]
page = st.sidebar.radio("Go to", pages)
if st.session_state.profile:
    st.sidebar.success(f"Hi {st.session_state.profile['name']}!")
if st.session_state.target:
    st.sidebar.info(f"Target: {st.session_state.target}")

# ---------- 1. PROFILE ----------
if page == pages[0]:
    st.header("👤 Tell us about yourself")
    name = st.text_input("Name")
    education = st.text_input("Education", "B.Tech Computer Science")
    year = st.selectbox("Year", ["1st", "2nd", "3rd", "4th"])
    interests = st.text_area("Interests", "Artificial Intelligence, Problem Solving")
    chosen = st.multiselect("Skills you already have", SKILLS)
    skills = {}
    if chosen:
        st.write("Rate yourself honestly (1 = beginner, 5 = expert):")
        for s in chosen:
            skills[s] = st.slider(s, 1, 5, 2, key=f"sk_{s}")
    goal = st.text_input("Career goal (type 'Not sure' if undecided)", "Not sure")
    if st.button("Save profile", type="primary"):
        if not name.strip():
            st.error("Please enter your name.")
        else:
            st.session_state.profile = {"name": name, "education": education, "year": year,
                                        "interests": interests, "skills": skills, "goal": goal}
            st.success("Profile saved! Go to 2. Career Paths.")

# ---------- 2. CAREER PATHS ----------
elif page == pages[1]:
    st.header("🔍 Discover career paths")
    if need("profile"):
        if st.button("Recommend careers for me", type="primary"):
            prompt = (
                "You are a career counsellor for engineering students in India.\n"
                "Student profile: " + profile_text() + "\n"
                "Recommend the 3 best technology career paths for this student. "
                'Return ONLY JSON in this format: {"careers":[{"role":"","match_percent":0,'
                '"why":"","recommended_skills":[""],"next_step":""}]}'
            )
            data = safe(prompt)
            if data:
                st.session_state.careers = data["careers"]
        if st.session_state.careers:
            for c in st.session_state.careers:
                st.subheader(c["role"])
                st.progress(min(int(c["match_percent"]), 100) / 100, text=f"{c['match_percent']}% match")
                st.write(c["why"])
                st.write("**Skills to build:** " + ", ".join(c["recommended_skills"]))
                st.info("Next step: " + c["next_step"])
            roles = [c["role"] for c in st.session_state.careers]
            pick = st.selectbox("Choose your target role", roles)
            custom = st.text_input("...or type any other role (optional)")
            if st.button("Set as my target"):
                st.session_state.target = custom.strip() or pick
                st.session_state.gaps = None
                st.session_state.roadmap = None
                st.session_state.projects = None
                st.session_state.questions = None
                st.session_state.done = {}
                st.success(f"Target set: {st.session_state.target}. Now open 3. Skill Gaps.")

# ---------- 3. SKILL GAPS ----------
elif page == pages[2]:
    st.header("📊 Skill gap analysis")
    if need("profile", "target"):
        if st.button("Analyse my gaps", type="primary"):
            res = run_parallel(
                {"gaps": (gaps_prompt(), True),
                 "projects": (projects_prompt(), True),
                 "questions": (questions_prompt(), True)},
                "Analysing gaps (projects and interview questions are prepared in the background)...")
            if res["gaps"]:
                st.session_state.gaps = res["gaps"]
            if res["projects"]:
                st.session_state.projects = res["projects"]["projects"]
            if res["questions"]:
                st.session_state.questions = res["questions"]["questions"]
        g = st.session_state.gaps
        if g:
            st.write(g["summary"])
            df = pd.DataFrame(g["gaps"])
            st.bar_chart(df.set_index("skill")[["current", "required"]])
            for row in g["gaps"]:
                gap = row["required"] - row["current"]
                icon = "🔴" if gap >= 3 else "🟠" if gap >= 1 else "🟢"
                st.write(f"{icon} **{row['skill']}**: level {row['current']}/{row['required']} - {row['reason']}")

# ---------- 4. ROADMAP ----------
elif page == pages[3]:
    st.header("🗺️ Personalised roadmap")
    if need("profile", "target", "gaps"):
        c1, c2 = st.columns(2)
        hours = c1.slider("Hours per week", 2, 40, 10)
        weeks = c2.slider("Target timeline (weeks)", 2, 24, 12)
        if st.button("Generate roadmap", type="primary"):
            data = build_roadmap(weeks, hours)
            if data:
                st.session_state.roadmap = data
                st.session_state.done = {}
        rm = st.session_state.roadmap
        if rm:
            for i, ph in enumerate(rm["phases"]):
                with st.expander(f"{ph['period']} - {ph['focus']}", expanded=(i == 0)):
                    for j, t in enumerate(ph["tasks"]):
                        key = f"p{i}t{j}"
                        st.session_state.done[key] = st.checkbox(
                            t, value=st.session_state.done.get(key, False), key="cb_" + key)
                    st.caption("🎯 Milestone: " + ph["milestone"])

# ---------- 5. PROJECTS ----------
elif page == pages[4]:
    st.header("🛠️ Project recommendations")
    if need("profile", "target"):
        label = "Regenerate projects" if st.session_state.projects else "Suggest projects"
        if st.button(label, type="primary"):
            data = safe(projects_prompt())
            if data:
                st.session_state.projects = data["projects"]
        for p in st.session_state.projects or []:
            with st.expander(f"{p['title']}  ({p['level']})", expanded=True):
                st.write(p["description"])
                st.write("**Skills:** " + ", ".join(p["skills_used"]))
                for n, s in enumerate(p["steps"], 1):
                    st.write(f"{n}. {s}")
                st.success("Portfolio tip: " + p["portfolio_tip"])

# ---------- 6. PROGRESS ----------
elif page == pages[5]:
    st.header("📈 Progress dashboard")
    if need("profile", "target", "roadmap"):
        rm = st.session_state.roadmap
        total = sum(len(p["tasks"]) for p in rm["phases"])
        done = sum(1 for v in st.session_state.done.values() if v)
        pct = done / total if total else 0
        m1, m2, m3 = st.columns(3)
        m1.metric("Tasks done", f"{done}/{total}")
        m2.metric("Roadmap complete", f"{int(pct * 100)}%")
        if st.session_state.gaps:
            gl = st.session_state.gaps["gaps"]
            req = sum(x["required"] for x in gl) or 1
            cur = sum(min(x["current"], x["required"]) for x in gl)
            m3.metric("Skill readiness", f"{int(cur / req * 100)}%")
        st.progress(pct, text="Overall progress")
        for i, p in enumerate(rm["phases"]):
            d = sum(1 for j in range(len(p["tasks"])) if st.session_state.done.get(f"p{i}t{j}"))
            st.write(f"**{p['period']} - {p['focus']}**")
            st.progress(d / len(p["tasks"]) if p["tasks"] else 0, text=f"{d}/{len(p['tasks'])} tasks")

        st.divider()
        st.subheader("🔄 Adaptive re-plan")
        st.write("Falling behind or moving faster? The AI will rebuild your remaining plan.")
        left = st.slider("Weeks remaining", 1, 24, 6)
        hrs = st.slider("Hours per week now", 2, 40, 8)
        note = st.text_input("What has been hard or easy?", "Maths is hard, coding is easy")
        if st.button("Re-plan with AI", type="primary"):
            finished, pending = [], []
            for i, p in enumerate(rm["phases"]):
                for j, t in enumerate(p["tasks"]):
                    (finished if st.session_state.done.get(f"p{i}t{j}") else pending).append(t)
            extra = ("Completed tasks (do not repeat): " + json.dumps(finished) +
                     "\nPending tasks (reprioritise): " + json.dumps(pending) +
                     f"\nStudent feedback: {note}\n")
            data = build_roadmap(left, hrs, extra, "Re-planning...")
            if data:
                st.session_state.roadmap = data
                st.session_state.done = {}
                st.success("Roadmap updated! Check 4. Roadmap.")

# ---------- 7. INTERVIEW PREP ----------
elif page == pages[6]:
    st.header("🎤 Interview preparation")
    if need("profile", "target"):
        label = "Regenerate questions" if st.session_state.questions else "Generate interview questions"
        if st.button(label, type="primary"):
            data = safe(questions_prompt())
            if data:
                st.session_state.questions = data["questions"]
        for n, item in enumerate(st.session_state.questions or []):
            st.write(f"**Q{n + 1}. {item['q']}**")
            st.caption("Hint: " + item["hint"])
            ans = st.text_area("Your answer", key=f"ans_{n}")
            if st.button("Get feedback", key=f"fb_{n}") and ans.strip():
                fb = safe("Interview question: " + item["q"] + "\nStudent answer: " + ans +
                          "\nGive short, kind feedback: what was good, what to improve, and a better sample answer.",
                          as_json=False)
                if fb:
                    st.write(fb)

# ---------- 8. AI COACH ----------
elif page == pages[7]:
    st.header("💬 AI career coach")
    if need("profile"):
        for m in st.session_state.chat:
            st.chat_message(m["role"]).write(m["content"])
        q = st.chat_input("Ask anything about your career...")
        if q:
            st.session_state.chat.append({"role": "user", "content": q})
            history = "\n".join(f"{m['role']}: {m['content']}" for m in st.session_state.chat[-8:])
            done = sum(1 for v in st.session_state.done.values() if v)
            prompt = (
                "You are a friendly, practical career coach for an Indian engineering student.\n"
                "Student: " + profile_text() + "\nTarget role: " + str(st.session_state.target) +
                f"\nRoadmap tasks completed: {done}\n"
                "Conversation:\n" + history + "\nReply briefly and give actionable advice."
            )
            ans = safe(prompt, as_json=False)
            if ans:
                st.session_state.chat.append({"role": "assistant", "content": ans})
            st.rerun()