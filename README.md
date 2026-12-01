# AI-CAREER-AGENT
CareerCompass AI is an AI-powered career guidance platform that helps students discover suitable career paths, identify skill gaps, generate personalized learning roadmaps, explore project ideas, track progress, and prepare for interviews using AI.
# 🧭 CareerCompass AI - AI-Powered Career Development Platform

## Problem
Many students struggle to choose a technology career, know which skills to build,
and tell whether they are making real progress. Generic roadmaps and scattered
advice leave them without a clear, personal direction.

## Solution
CareerCompass AI is a personalised career companion. It takes a student's background,
skills and interests, then recommends career paths, finds skill gaps, builds a
week-by-week learning roadmap, suggests portfolio projects, tracks progress, and
re-plans automatically when the student falls behind or moves faster.

## Demo
🎥 Demo video: https://drive.google.com/file/d/1mLEnARBx5sQGefR4MrYRTFJtkMxgKKCy/view?usp=drivesdk
🌐 Live app: https://ai-career-agent-gag9vhglxtlmmxelx38mcb.streamlit.app/

> ⚠️ **Note:** This app is hosted on Streamlit Community Cloud's free tier, which puts apps
> to sleep after about 12 hours without visitors. If you see a "gone to sleep" page, click
> **"Yes, get this app back up!"** and wait about 1 minute. The full working demo is also
> shown in the demo video above.

## Features
- **Profile onboarding:** education, year, interests and skill self-ratings (1-5)
- **Career exploration:** AI-recommended career paths with match % and next steps
- **Skill gap analysis:** current vs required level per skill, with a chart
- **Personalised roadmap:** phases, tasks and milestones based on hours per week and timeline
- **Project recommendations:** beginner, intermediate and advanced portfolio projects
- **Progress dashboard:** task completion, per-phase progress and a skill readiness score
- **Adaptive re-planning:** the AI rebuilds the remaining plan from completed tasks and student feedback
- **Interview prep:** role-specific questions with AI feedback on the student's answers
- **AI career coach:** chat that knows the student's profile, target role and progress

## How AI is Used
Every recommendation is generated from the individual student's profile, not from fixed templates:
1. Career paths are matched to the student's interests and skills.
2. Skill gaps are scored (current vs required level) for the chosen target role.
3. The roadmap is written in phases, in parallel, to fit the student's weekly hours and timeline.
4. The re-plan feature reads completed and pending tasks plus feedback, then adjusts the plan.
5. Interview feedback and the coach respond to the student's own answers and progress.

Structured JSON output from the model drives the charts, cards and checklists in the interface.

## Tech Stack
- Python
- Streamlit (web interface)
- Pandas (data and charts)
- python-dotenv (local configuration)
- Groq API with the Groq Python SDK (`groq`)

## AI Tools Used
- **Groq API** - model: `openai/gpt-oss-20b` - used for career recommendations, skill gap
  analysis, roadmap generation, project suggestions, interview questions and feedback,
  and the AI coach.

## Setup
1. Clone this repository:
   `git clone <your-repo-url>` and open the folder
2. Install dependencies:
   `pip install -r requirements.txt`
3. Get a free API key from https://console.groq.com
4. Create a `.env` file in the project folder:
   `GROQ_API_KEY=your_key_here`
5. Run the app:
   `streamlit run app.py`

## Deployment
Deployed on Streamlit Community Cloud. The API key is stored in the app's Secrets
setting as `GROQ_API_KEY`, never in the repository.

## Project Structure
- `app.py` - the full application
- `requirements.txt` - Python dependencies
- `.gitignore` - keeps `.env` and secrets out of the repository
