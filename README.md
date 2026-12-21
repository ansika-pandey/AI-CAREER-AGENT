# 🧭 CareerCompass AI - A Personalised Skills-to-Livelihood Guide for Rural Youth

Adaptics Open Innovation Hackathon prototype.

Many young people in villages and small towns finish 10th, 12th or a degree without knowing which exams,
courses or livelihoods exist, whether they are eligible, or what the next step is. CareerCompass AI gives
them a personal, step-by-step path in simple language (English, Hindi or Marathi) that works on a phone browser.

## Demo
🎥 Demo video: PASTE_LINK
🌐 Live app: https://ai-career-agent-wxthgcvvwq3uhb7jdsgyjk.streamlit.app/

## What a student can do
1. **Create a profile** that starts from where they really are: 10th pass, 11th-12th, 12th pass, diploma/ITI, bachelor's or higher,
   with stream or degree subject, interests, skills and the goal they have (study, government job, private job, own work).
2. **Talk to a small AI guide** that asks easy questions to discover interests when they are not sure what they like.
3. **Explore exams and paths** for their level: entrance exams (JEE, NEET, CUET, CLAT, state CETs, CA and more), government and
   defence exams (railways, SSC, banking, NDA, Navy/Army/Air Force Agniveer, Coast Guard, AAI Air Traffic Control, India Post...),
   and free skill and self-employment schemes (ITI, Skill India, RSETI, DDU-GKY, Mudra, KVK, CSC...).
4. **See ALL career options** that fit them, then choose **1 main and up to 2 optional** careers.
5. **Check college cutoffs** for the colleges they want (live, with sources).
6. **Skill gaps, skill quiz, roadmap (any number of weeks and hours, PDF download), practical projects, progress tracking,
   interview practice with scores, and an AI coach.**
7. **Find the latest jobs, internships and apprenticeships** from official portals and trusted sites.
8. **Share a roadmap** with family or a mentor by link or WhatsApp. Progress is saved after login.

## How the information stays current (RAG)
A language model alone can be out of date. CareerCompass AI uses **retrieval-augmented generation**:

* **Curated knowledge base** (`data/kb.json`): stable facts only - which exams exist, who can apply, what skills a career needs, which
  free platforms exist. Each card shows the guide's review date.
* **Live retrieval** (Tavily search restricted to official `.gov.in` / `.nic.in` and other trusted domains): for notification dates,
  vacancies, cutoffs, internships and courses. Pages are fetched when the student asks.
* **Grounded answers**: the AI may answer **only** from the numbered sources, copies details exactly, and says "see source" when a
  detail is missing. Links shown to students always come from the search results, never from the AI.
* **Trust labels**: every source is marked as official or unofficial, with the time it was fetched.
* If live search is off or nothing is found, the app says so and shows official portals instead of guessing.

## Tech stack
Python, Streamlit, Groq API (`openai/gpt-oss-20b`), Tavily Search API, Firebase Firestore, ReportLab, Brevo email API.

## AI tools and services used
* Groq API - model `openai/gpt-oss-20b` for guidance, quizzes, roadmaps, projects, interview feedback and coaching
* Tavily Search API - live retrieval from official websites
* Firebase Firestore - saved profiles and progress
* Brevo - verification and password-reset emails

## Project structure
```
app.py            entry point: menu, login, background autosave
data/kb.json      curated knowledge base (exams, schemes, careers, skills, free resources)
tools/build_kb.py script that regenerates data/kb.json
core/             ai, kb (matching), retrieval (live search), rag (grounded answers), planner, state, storage, pdfgen, share, nav
views/            one file per page
```

## Run locally
1. `pip install -r requirements.txt`
2. Copy `.env.example` to `.env`; set `GROQ_API_KEY` and `TAVILY_API_KEY` (keep `STORAGE_BACKEND=local`, `EMAIL_DEV_MODE=1`)
3. `streamlit run app.py`

## Deploy (Streamlit Community Cloud, no card)
Add to the app **Secrets**:
```
GROQ_API_KEY = "gsk_..."
TAVILY_API_KEY = "tvly-..."
STORAGE_BACKEND = "firestore"
ADMIN_USERNAME = "..."
ADMIN_PASSWORD = "..."
BREVO_API_KEY = "xkeysib-..."
EMAIL_SENDER = "..."
FIREBASE_SERVICE_ACCOUNT = '''{ ...service account JSON... }'''
```

## Honest limits
* Live information depends on what official websites publish. Students are always told to confirm on the official site.
* Cutoffs are read from public pages and are shown only when a number is present in the source.
* PDF download is for English. Hindi and Marathi roadmaps use the printable page (Print → Save as PDF).
* The guide's interface labels are in English; AI answers can be Hindi or Marathi.
* The knowledge base is reviewed by hand; a mentor review of it is planned.

## Privacy
No phone numbers or ID numbers are collected. Passwords are salted and hashed. Only the owner can see feedback and usage counts.
