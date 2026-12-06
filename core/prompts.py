"""
prompts.py - every instruction we send to the AI lives here.
Changing the wording of a prompt changes the AI's behaviour, so this is the
file to edit when you want better answers.
"""
import json

import streamlit as st

from core.state import profile_text

SKILLS = [
    "Python", "Java", "C/C++", "JavaScript", "HTML/CSS", "React", "Node.js",
    "SQL", "Git", "Data Structures", "Statistics", "Linear Algebra",
    "Machine Learning", "Deep Learning", "Cloud (AWS/Azure)", "Linux",
    "Docker", "Cybersecurity basics",
]

COMPANY_TYPES = [
    "Any",
    "Product-based companies",
    "Service-based companies (TCS, Infosys, Wipro style)",
    "Startups",
    "Core / research roles",
]


def careers_prompt():
    return ("You are a career counsellor for engineering students in India.\n"
            "Student profile: " + profile_text() + "\n"
            "Recommend the 3 best technology career paths for this student. "
            'Return ONLY JSON in this format: {"careers":[{"role":"","match_percent":0,'
            '"why":"","recommended_skills":[""],"next_step":""}]}')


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


def resume_prompt(text):
    return ("Extract profile details from this resume for an engineering student.\n"
            "Choose skills ONLY from this list: " + ", ".join(SKILLS) + ".\n"
            "Rate each skill 1-5 using evidence in the resume (projects, experience, certificates). "
            "Be honest; do not inflate. 'year' must be one of 1st, 2nd, 3rd, 4th "
            "(best guess, or empty if unknown).\n"
            'Return ONLY JSON: {"education":"","year":"","interests":"",'
            '"skills":[{"skill":"","level":1}],"goal":""}\n\nRESUME:\n' + text[:6000])


def jd_prompt(text):
    return ("You are a technical recruiter and mentor.\nStudent profile: " + profile_text() + "\n"
            "Compare the student with this job description. Give an honest match percentage, "
            "list the 6 to 8 most important skills the job needs with the student's current level (0-5) "
            "and the level the job needs (0-5), plus 3 resume tips for applying to this job.\n"
            'Return ONLY JSON: {"role_title":"","match_percent":0,"summary":"",'
            '"gaps":[{"skill":"","current":0,"required":0,"reason":""}],"resume_tips":[""]}'
            "\n\nJOB DESCRIPTION:\n" + text[:6000])


def quiz_prompt(skill, level):
    return (f"Write 5 multiple-choice questions to test the skill '{skill}' for an engineering fresher "
            f"who claims level {level} out of 5. Mix easy and medium difficulty. "
            "Each question has exactly 4 options and exactly one correct answer. "
            'Return ONLY JSON: {"questions":[{"q":"","options":["","","",""],'
            '"answer_index":0,"explanation":""}]}')


def feedback_prompt(question, answer):
    return ("You are a strict but kind interviewer for a fresher.\n"
            "Question: " + question + "\nCandidate answer: " + answer + "\n"
            "Score the answer from 0 to 10 (10 = excellent). "
            'Return ONLY JSON: {"score":0,"strengths":"","improve":"","better_answer":""}')


def coach_prompt(history, done_count):
    return ("You are a friendly, practical career coach for an Indian engineering student.\n"
            "Student: " + profile_text() + "\nTarget role: " + str(st.session_state.target) +
            f"\nRoadmap tasks completed: {done_count}\n"
            "Conversation:\n" + history + "\nReply briefly and give actionable advice.")


def gaps_json():
    return json.dumps(st.session_state.gaps["gaps"])
