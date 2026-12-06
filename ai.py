"""
ai.py - everything that talks to the Groq API.

* ask_ai       : one request to the model (with retries)
* run_parallel : several requests at the same time (much faster)
* safe         : one request with a spinner and friendly error message
"""
import json
import os
import time
from concurrent.futures import ThreadPoolExecutor

import streamlit as st
from groq import Groq

MODEL = os.getenv("GROQ_MODEL", "openai/gpt-oss-20b")

_state = {"key": "", "client": None}


def _read_key():
    try:
        key = st.secrets["GROQ_API_KEY"]      # Streamlit Cloud secrets
    except Exception:
        key = os.getenv("GROQ_API_KEY")       # .env or Cloud Run environment variable
    return (key or "").strip().strip('"').strip("'")


def init_ai():
    """Call once at start-up (main thread). Returns False if no key was found."""
    _state["key"] = _read_key()
    _state["client"] = None
    return bool(_state["key"])


def _client():
    if _state["client"] is None:
        _state["client"] = Groq(api_key=_state["key"])
    return _state["client"]


def extract_json(text):
    """Pulls the JSON object out of the model's reply, even if it adds extra text."""
    text = text.strip()
    if text.startswith("```"):
        text = text.strip("`").removeprefix("json").strip()
    start, end = text.find("{"), text.rfind("}")
    if start != -1 and end != -1:
        text = text[start:end + 1]
    return json.loads(text)


def ask_ai(prompt, as_json=False):
    """Send one request to Groq. Retries on rate limits, cut-off or invalid JSON."""
    last_error = None
    for attempt in range(3):
        for use_reasoning in (True, False):
            try:
                kwargs = {
                    "model": MODEL,
                    "messages": [{"role": "user", "content": prompt}],
                    "max_completion_tokens": 4000,
                }
                if use_reasoning:
                    kwargs["reasoning_effort"] = "low"   # faster, leaves room for the answer
                if as_json:
                    kwargs["response_format"] = {"type": "json_object"}
                response = _client().chat.completions.create(**kwargs)
                text = (response.choices[0].message.content or "").strip()
                if not text:
                    raise ValueError("The AI returned an empty response.")
                return extract_json(text) if as_json else text
            except Exception as e:
                last_error = e
                msg = str(e).lower()
                if "401" in msg or "invalid_api_key" in msg:
                    raise RuntimeError(f"Groq API error: {e}") from e
                if use_reasoning and "reasoning" in msg:
                    continue            # model rejected the setting: retry without it
                break
        time.sleep(2 * (attempt + 1))
    raise RuntimeError(f"Groq API error: {last_error}") from last_error


@st.cache_resource
def _store():
    return {}                                     # remembers answers (speed + demo safety)


def _cached_call(store, prompt, as_json):
    key = (prompt, as_json)
    if key in store:
        return store[key]
    value = ask_ai(prompt, as_json)
    if len(store) > 300:                          # keep memory small
        store.clear()
    store[key] = value
    return value


def run_parallel(jobs, msg="AI is thinking..."):
    """jobs = {name: (prompt, as_json)}. Runs them all at the same time."""
    store = _store()
    results = {}
    start = time.time()
    with st.spinner(msg):
        with ThreadPoolExecutor(max_workers=len(jobs)) as pool:
            futures = {n: pool.submit(_cached_call, store, p, j) for n, (p, j) in jobs.items()}
            for name, fut in futures.items():
                try:
                    results[name] = fut.result()
                except Exception as e:
                    results[name] = None
                    st.error(f"AI error ({name}): {e}. Wait a few seconds and click again.")
    st.session_state["last_call"] = f"{time.time() - start:.1f}s"
    return results


def safe(prompt, as_json=True, msg="AI is thinking..."):
    return run_parallel({"main": (prompt, as_json)}, msg)["main"]
