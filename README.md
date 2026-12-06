# 🧭 CareerCompass AI - AI-Powered Career Development Platform

An AI career companion for students. It recommends careers, verifies skills with quizzes,
matches the student against real job postings, builds a personalised week-by-week roadmap,
tracks progress, re-plans adaptively, and lets students download or share their plan.

## Demo
🎥 Demo video: PASTE_GOOGLE_DRIVE_LINK
🌐 Live app: https://ai-career-agent-yhu3anda7df27642pz9mwi.streamlit.app/

## Features
- **Accounts with saved progress** (username + PIN). Data survives refreshes (Firestore).
- **Resume import** - paste a resume and the profile fills itself in.
- **Company-type mode** - product / service / startup / research advice changes every output.
- **Career paths** with match % and next steps.
- **Job match** - paste a job description to get a match %, missing skills and resume tips.
- **Skill gap analysis** with a current-vs-required chart.
- **Verified skill quiz** - AI-written MCQs compare your self-rating with real performance.
- **Personalised roadmap** based on hours per week and timeline, with a task checklist.
- **Download and share** - Markdown, printable HTML (save as PDF), public share link, WhatsApp, email.
- **Progress dashboard** - tasks, readiness score, verified skills, interview average.
- **Adaptive re-plan** from completed tasks and student feedback.
- **Interview prep with scoring** - every answer gets a 0-10 score and a better sample answer.
- **AI coach** chat that knows the student's profile and progress.

## Tech Stack
Python, Streamlit, Pandas, Groq API (`openai/gpt-oss-20b`), Google Cloud Firestore, Docker, Google Cloud Run.

## AI Tools Used
- **Groq API** - model `openai/gpt-oss-20b` for every AI feature above.

## Project Structure
```
app.py            entry point: login, menu, autosave
core/
  ai.py           Groq calls, retries, parallel requests, caching
  prompts.py      all AI instructions
  planner.py      parallel roadmap builder
  state.py        session memory, autosave, profile text
  storage.py      local JSON or Firestore (accounts, progress, share links)
  share.py        Markdown / HTML export, WhatsApp and email links
views/            one file per page
Dockerfile        container for Cloud Run
```

## Run locally
1. `pip install -r requirements.txt`
2. Copy `.env.example` to `.env` and set `GROQ_API_KEY` (keep `STORAGE_BACKEND=local`).
3. `streamlit run app.py`

## Deploy on Google Cloud Run
See the step-by-step commands in the project guide (Firestore database + `gcloud run deploy`).
The API key is passed as an environment variable and is never stored in the repository.
