"""
prompts.py - every instruction we send to the AI.

Rules used everywhere: answer only from the facts we give, never invent dates, fees,
vacancies, cutoffs or web addresses, and say "check the official website" for anything
that changes with time.
"""
import json

import streamlit as st

from core import kb
from core.state import lang_rule, profile_text

SAFE_RULES = ("Never invent exam dates, vacancies, fees, cutoffs, salaries or web addresses. "
              "For anything that changes with time, say 'check the official website'. "
              "Be encouraging and respectful. Do not stereotype by gender, caste, religion or region.")


def interest_chat_prompt(messages):
    convo = "\n".join(f"{m['role']}: {m['content']}" for m in messages[-12:])
    asked = sum(1 for m in messages if m["role"] == "assistant")
    return (
        "You are a friendly career guide talking to a young person from rural India who may never have had career guidance. "
        "Goal: discover what they enjoy and what they are good at.\n"
        f"{lang_rule()}\n"
        "Ask ONE short, simple question at a time about daily life: what they enjoy doing, what people ask them to help with, "
        "what work they see around them and admire, subjects they like, and any dream. No jargon. Do not list careers yet.\n"
        f"You have asked {asked} questions so far. "
        + ("You have enough now: thank them warmly in one sentence and tell them to press 'Finish' to see their interests. "
           if asked >= 6 else "Ask the next question now. ")
        + "Reply with only your message.\n\nConversation so far:\n" + convo)


def interest_summary_prompt(messages):
    convo = "\n".join(f"{m['role']}: {m['content']}" for m in messages)
    ids = ", ".join(f"{k} ({v})" for k, v in kb.interests().items())
    return ("From this conversation, find the young person's interests and strengths.\n"
            f"{lang_rule()}\n"
            f"Choose interests ONLY from these ids: {ids}. Choose 3 to 6.\n"
            'Return ONLY JSON: {"interests":["id"],"strengths":["short phrase"],"summary":"2 friendly sentences",'
            '"ideas":["career or livelihood idea"]}\n\nConversation:\n' + convo)


def fit_prompt(careers):
    items = "\n".join(f"- id={c['id']}: {kb.career_brief(c)}" for c in careers)
    return ("A student asked why these careers could suit them. For each career write 2 short sentences explaining "
            "why it fits THIS student (use their interests, skills and situation) and one honest challenge.\n"
            f"{lang_rule()} {SAFE_RULES}\nStudent: {profile_text()}\nCareers:\n{items}\n"
            'Return ONLY JSON: {"notes":{"<career id>":"text"}}')


def gaps_prompt(career_obj, rows):
    return ("You are a kind mentor for a rural youth. For the skills below, explain in ONE short sentence each why it matters "
            "for this career and the first simple step to improve it using free resources.\n"
            f"{lang_rule()} {SAFE_RULES}\nStudent: {profile_text()}\n{kb.career_brief(career_obj)}\n"
            f"Skills (current level 0-5 / needed level): {json.dumps(rows)}\n"
            f"Free resources you may mention (names only):\n{kb.resources_text()}\n"
            'Return ONLY JSON: {"summary":"2 sentences on where the student stands","reasons":{"<skill name exactly as given>":"one sentence"}}')


def quiz_prompt(skill, level):
    return (f"Write 5 multiple-choice questions to test the skill '{skill}' for a rural youth who rates themselves {level} out of 5. "
            "Use simple, practical, everyday-context questions suitable for exams or jobs in India. "
            "Each question has exactly 4 options and exactly one correct answer.\n"
            f"{lang_rule()}\n"
            'Return ONLY JSON: {"questions":[{"q":"","options":["","","",""],"answer_index":0,"explanation":""}]}')


def projects_prompt(career_obj):
    kind = career_obj["kind"]
    what = {"exam": "practice tasks for exam preparation (study routines, mock tests, fitness plan, document checklist)",
            "skill": "hands-on practice jobs that build a portfolio of real work (small paid or volunteer jobs)",
            "study": "mini projects and practical activities that prepare the student for the course",
            "business": "small real-life business or community projects with a first customer"}[kind]
    return (f"Suggest 3 practical activities for a rural youth aiming for: {career_obj['title']}. They should be {what}. "
            "One beginner, one intermediate, one advanced. Use only tools a student with a phone and little money can access.\n"
            f"{lang_rule()} {SAFE_RULES}\nStudent: {profile_text()}\n{kb.career_brief(career_obj)}\n"
            'Return ONLY JSON: {"projects":[{"title":"","level":"","description":"","skills_used":[""],"steps":[""],"portfolio_tip":""}]}')


def questions_prompt(career_obj):
    kind = {"exam": "the interview, personality test or viva that comes after the written exam",
            "skill": "a job interview or trade test for a fresher",
            "study": "an admission interview or counselling round",
            "business": "questions from a bank loan officer, customer or local supplier"}[career_obj["kind"]]
    return (f"Give 6 practice questions for {kind}, for a rural youth aiming for: {career_obj['title']}. "
            "Mix basic knowledge, situation and personal questions. Each has a short hint.\n"
            f"{lang_rule()}\nStudent: {profile_text()}\n"
            'Return ONLY JSON: {"questions":[{"q":"","hint":""}]}')


def feedback_prompt(question, answer):
    return ("You are a strict but kind interviewer for a young job seeker from rural India.\n"
            f"{lang_rule()}\nQuestion: {question}\nCandidate answer: {answer}\n"
            "Score the answer from 0 to 10 (10 = excellent). Give honest, encouraging feedback.\n"
            'Return ONLY JSON: {"score":0,"strengths":"","improve":"","better_answer":""}')


def coach_prompt(history, done_count, sources_text="", career_text=""):
    base = ("You are a friendly, practical career coach for a young person from rural India.\n"
            f"{lang_rule()} {SAFE_RULES}\nStudent: {profile_text()}\n{career_text}"
            f"Roadmap tasks completed: {done_count}\n")
    if sources_text:
        base += ("Use ONLY the numbered SOURCES below for facts about dates, vacancies, cutoffs, fees or rules. "
                 "Cite them like [1]. If the sources do not contain the answer, say so and point to the official website.\n"
                 f"SOURCES:\n{sources_text}\n")
    return base + "Conversation:\n" + history + "\nReply briefly (under 150 words) with actionable advice."


def progress_feedback_prompt(stats_text, career_text):
    return ("You are a kind coach. Give the student feedback on their progress: what is going well, what to fix this week, "
            "and one motivating sentence. Be specific and honest, under 150 words.\n"
            f"{lang_rule()} {SAFE_RULES}\nStudent: {profile_text()}\n{career_text}Progress:\n{stats_text}")
