# 🧭 CareerCompass AI - AI-Powered Career Development Platform

An AI career companion for students. It recommends careers, verifies skills with quizzes,
matches the student against real job postings, builds a personalised week-by-week roadmap,
tracks progress, re-plans adaptively, and lets students download or share their plan.

## Live app
🌐 Live app: https://ai-career-agent-cenxcbvtw44yag9z8fz58m.streamlit.app/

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



