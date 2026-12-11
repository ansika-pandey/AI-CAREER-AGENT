# 🧭 CareerCompass AI - AI-Powered Career Development Platform

An AI career companion for students. It recommends careers, verifies skills with quizzes,
matches the student against real job postings, builds a personalised week-by-week roadmap,
tracks progress, re-plans adaptively, and lets students download or share their plan.

## Demo
🎥 Demo video: PASTE_GOOGLE_DRIVE_LINK
🌐 Live app: PASTE_STREAMLIT_LINK

> The app runs on Streamlit Community Cloud's free tier. If you see a "gone to sleep" page,
> click **"Yes, get this app back up!"** and wait about a minute.

## Features
- **Accounts with saved progress** (username, email and password, stored in Firebase Firestore). The saved profile is ready every time you log in.
- **Email verification and password reset** with one-time codes, so a forgotten password never loses the student's data.
- **Resume import**, **company-type mode**, **career paths**, **job match**, **skill gap analysis**
- **Verified skill quiz** comparing self-rating with real performance
- **Personalised roadmap** with a task checklist, **projects**, **progress dashboard**, **adaptive re-plan**
- **Download and share** roadmaps and projects (Markdown, printable HTML, public link, WhatsApp, email)
- **Interview prep with 0-10 scoring** and an **AI coach**
- **Feedback page** for students, and a private **admin dashboard** for the owner (users, logins, feedback)

## Tech Stack
Python, Streamlit, Pandas, Groq API (`openai/gpt-oss-20b`), Firebase Firestore, Brevo email API, GitHub Actions.

## AI Tools Used
- **Groq API** - model `openai/gpt-oss-20b` for every AI feature.

## Project Structure
```
app.py            entry point: login, menu, autosave
core/             ai.py, prompts.py, planner.py, state.py, storage.py, share.py
views/            one file per page (profile, quiz, roadmap, admin, feedback, ...)
scripts/keep_awake.py + .github/workflows/keep_awake.yml   keeps the free app from sleeping
```

## Run locally
1. `pip install -r requirements.txt`
2. Copy `.env.example` to `.env`, set `GROQ_API_KEY` (keep `STORAGE_BACKEND=local`).
3. `streamlit run app.py`

## Deploy on Streamlit Community Cloud (no card needed)
In the app's **Settings -> Secrets** add (use the exact `'''` quotes for the JSON):
```
GROQ_API_KEY = "gsk_..."
STORAGE_BACKEND = "firestore"
ADMIN_USERNAME = "your_username"
ADMIN_PASSWORD = "a-strong-password"
BREVO_API_KEY = "xkeysib-..."
EMAIL_SENDER = "address-verified-in-brevo@example.com"
FEEDBACK_NOTIFY_EMAIL = "your-own-address@example.com"
FIREBASE_SERVICE_ACCOUNT = '''
{ ...contents of the Firebase service-account JSON file... }
'''
```
Keys are never stored in the repository.
