"""
storage.py - saves and loads user data.

Two backends, chosen by the STORAGE_BACKEND environment variable:
  * "local"     -> a JSON file on your computer (default, great for development)
  * "firestore" -> Google Firestore (used on Cloud Run, survives restarts)

This file does NOT import streamlit, so it is easy to test on its own.
"""
import hashlib
import json
import os
import re
import secrets
import threading

BACKEND = os.getenv("STORAGE_BACKEND", "local").strip().lower()
LOCAL_FILE = os.getenv("LOCAL_DB_FILE", "local_db.json")

_lock = threading.Lock()
_fs_client = None


# ---------------------------------------------------------------- low level
def _fs():
    """Create the Firestore client once and reuse it."""
    global _fs_client
    if _fs_client is None:
        from google.cloud import firestore
        _fs_client = firestore.Client(project=os.getenv("GOOGLE_CLOUD_PROJECT") or None)
    return _fs_client


def _read_local():
    if not os.path.exists(LOCAL_FILE):
        return {}
    try:
        with open(LOCAL_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return {}


def _write_local(db):
    tmp = LOCAL_FILE + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(db, f)
    os.replace(tmp, LOCAL_FILE)


def _get(collection, doc_id):
    if BACKEND == "firestore":
        snap = _fs().collection(collection).document(doc_id).get()
        return snap.to_dict() if snap.exists else None
    with _lock:
        return _read_local().get(collection, {}).get(doc_id)


def _merge(collection, doc_id, fields):
    """Create the document or update only the given fields."""
    if BACKEND == "firestore":
        _fs().collection(collection).document(doc_id).set(fields, merge=True)
        return
    with _lock:
        db = _read_local()
        db.setdefault(collection, {}).setdefault(doc_id, {}).update(fields)
        _write_local(db)


# ---------------------------------------------------------------- users
def _hash_pin(pin, salt):
    return hashlib.sha256((salt + pin).encode("utf-8")).hexdigest()


def _clean_username(username):
    return (username or "").strip().lower()


def _unpack(doc):
    """User data is stored as one JSON string, so any key names are safe."""
    doc = dict(doc)
    try:
        doc["data"] = json.loads(doc.get("data_json") or "{}")
    except Exception:
        doc["data"] = {}
    return doc


def register_or_login(username, pin):
    """Returns (ok, message, user_doc). Creates the account if the name is new."""
    name = _clean_username(username)
    if not re.fullmatch(r"[a-z0-9_-]{3,30}", name):
        return False, "Username must be 3-30 letters, numbers, - or _.", None
    if len(pin or "") < 4:
        return False, "PIN must be at least 4 characters.", None

    doc = _get("users", name)
    if doc is None:
        salt = secrets.token_hex(8)
        doc = {
            "salt": salt,
            "pin_hash": _hash_pin(pin, salt),
            "token": secrets.token_hex(16),
            "data_json": "{}",
        }
        _merge("users", name, doc)
        return True, "Account created!", _unpack(doc)

    if not secrets.compare_digest(_hash_pin(pin, doc["salt"]), doc["pin_hash"]):
        return False, "Wrong PIN for this username.", None
    return True, "Welcome back!", _unpack(doc)


def login_with_token(username, token):
    """Used after a page refresh: the URL carries ?u=name&t=token."""
    doc = _get("users", _clean_username(username))
    if doc and token and secrets.compare_digest(str(doc.get("token", "")), str(token)):
        return _unpack(doc)
    return None


def save_user_data(username, data):
    _merge("users", _clean_username(username), {"data_json": json.dumps(data, default=str)})


# ---------------------------------------------------------------- shared roadmaps
def create_share(payload):
    share_id = secrets.token_urlsafe(6)
    _merge("shares", share_id, {"payload_json": json.dumps(payload, default=str)})
    return share_id


def get_share(share_id):
    if not re.fullmatch(r"[A-Za-z0-9_-]{4,40}", share_id or ""):
        return None
    doc = _get("shares", share_id)
    if not doc:
        return None
    try:
        return json.loads(doc.get("payload_json") or "{}")
    except Exception:
        return None
