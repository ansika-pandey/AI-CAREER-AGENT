"""
retrieval.py - live web search (Tavily) restricted to trusted websites.

Why: exam dates, vacancies, cutoffs and courses change every month. A language model
alone cannot know them, so we fetch fresh pages first and let the AI answer only from them.

Needs TAVILY_API_KEY (free plan, no card). Without it everything still works from the
curated knowledge base and official links. This file does not need Streamlit.
"""
import json
import threading
import time
import urllib.error
import urllib.request
from datetime import datetime, timedelta, timezone
from urllib.parse import urlparse

from core.storage import setting

TAVILY_URL = "https://api.tavily.com/search"
CACHE_TTL = 6 * 3600           # the same search is reused for 6 hours (saves free credits)
_cache = {}
_lock = threading.Lock()
IST = timezone(timedelta(hours=5, minutes=30))


def configured():
    return bool(setting("TAVILY_API_KEY").strip())


def now_ist():
    return datetime.now(IST)


def now_text():
    return now_ist().strftime("%d %b %Y, %I:%M %p IST")


def domain_of(url):
    host = (urlparse(url or "").hostname or "").lower()
    return host[4:] if host.startswith("www.") else host


def is_official(url, official_domains):
    host = domain_of(url)
    return any(host == d or host.endswith("." + d) for d in official_domains)


def search(query, domains=None, time_range=None, topic="general", max_results=6, depth="basic"):
    """Returns {ok, results:[{title,url,content,date}], error, as_of, cached}."""
    key = (query, tuple(domains or ()), time_range, topic, max_results, depth)
    with _lock:
        hit = _cache.get(key)
        if hit and time.time() - hit[0] < CACHE_TTL:
            return dict(hit[1], cached=True)
    api_key = setting("TAVILY_API_KEY").strip()
    if not api_key:
        return {"ok": False, "error": "Live search is not switched on for this app yet.",
                "results": [], "as_of": now_text(), "cached": False}
    payload = {"query": query[:380], "search_depth": depth, "topic": topic,
               "max_results": max_results, "include_answer": False}
    if domains:
        payload["include_domains"] = list(domains)[:300]
    if time_range:
        payload["time_range"] = time_range
    request = urllib.request.Request(
        TAVILY_URL, data=json.dumps(payload).encode("utf-8"), method="POST",
        headers={"Content-Type": "application/json", "Authorization": f"Bearer {api_key}"})
    try:
        with urllib.request.urlopen(request, timeout=30) as response:
            data = json.loads(response.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        detail = e.read().decode("utf-8", "ignore")[:200]
        return {"ok": False, "error": f"Search service error {e.code}: {detail}", "results": [],
                "as_of": now_text(), "cached": False}
    except Exception as e:
        return {"ok": False, "error": f"Could not reach the search service: {e}", "results": [],
                "as_of": now_text(), "cached": False}
    results = []
    for r in data.get("results", []):
        if r.get("url"):
            results.append({"title": (r.get("title") or r["url"])[:160], "url": r["url"],
                            "content": (r.get("content") or "")[:1500],
                            "date": r.get("published_date") or ""})
    out = {"ok": True, "results": results, "error": "", "as_of": now_text(), "cached": False}
    if results:
        with _lock:
            if len(_cache) > 300:
                _cache.clear()
            _cache[key] = (time.time(), out)
    return out
