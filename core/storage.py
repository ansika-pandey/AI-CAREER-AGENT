"""
storage.py - saves and loads everything that must survive a refresh.

Two backends, chosen by the STORAGE_BACKEND setting:
  * "local"     -> a JSON file on your computer (default, great for development)
  * "firestore" -> Google Firestore (free Firebase plan, works on Streamlit Cloud)

Collections:  users, shares (public roadmap links), feedback, stats (counters)
This file does not need Streamlit, so it is easy to test on its own.
"""
import hashlib
import json
import os
import re
import secrets
import threading
import time
from datetime import datetime, timezone

_lock = threading.Lock()
_fs_client = None


# ---------------------------------------------------------------- settings
def _env(name, default=""):
    """Reads a setting from environment variables first, then Streamlit secrets."""
    value = os.getenv(name)
    if value:
        return value
    try:
        import streamlit as st
        if name in st.secrets:
            return str(st.secrets[name])
    except Exception:
        pass
    return default


def _backend():
    return _env("STORAGE_BACKEND", "local").strip().lower()


def _local_file():
    return _env("LOCAL_DB_FILE", "local_db.json")


def _now():
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def _eq(a, b):
    """Constant-time comparison that also works with non-ASCII text."""
    return secrets.compare_digest(str(a).encode("utf-8"), str(b).encode("utf-8"))


def setting(name, default=""):
    """Public version of _env (used by mailer.py)."""
    return _env(name, default)


def admin_username():
    """The owner's username (set ADMIN_USERNAME in settings). Empty = no admin."""
    return _clean_username(_env("ADMIN_USERNAME"))


# ---------------------------------------------------------------- low level
def _credentials_info():
    raw = _env("FIREBASE_SERVICE_ACCOUNT").strip()
    if raw:
        return json.loads(raw, strict=False)
    try:
        import streamlit as st
        if "firebase" in st.secrets:
            return dict(st.secrets["firebase"])
    except Exception:
        pass
    return None


def _fs():
    """Create the Firestore client once and reuse it."""
    global _fs_client
    if _fs_client is None:
        from google.cloud import firestore
        info = _credentials_info()
        if info:
            from google.oauth2 import service_account
            creds = service_account.Credentials.from_service_account_info(info)
            _fs_client = firestore.Client(project=info.get("project_id"), credentials=creds)
        else:
            _fs_client = firestore.Client(project=_env("GOOGLE_CLOUD_PROJECT") or None)
    return _fs_client


def _read_local():
    path = _local_file()
    if not os.path.exists(path):
        return {}
    try:
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return {}


def _write_local(db):
    path = _local_file()
    tmp = path + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(db, f)
    os.replace(tmp, path)


def _get(collection, doc_id):
    if _backend() == "firestore":
        snap = _fs().collection(collection).document(doc_id).get()
        return snap.to_dict() if snap.exists else None
    with _lock:
        return _read_local().get(collection, {}).get(doc_id)


def _merge(collection, doc_id, fields):
    """Create the document or update only the given fields."""
    if _backend() == "firestore":
        _fs().collection(collection).document(doc_id).set(fields, merge=True)
        return
    with _lock:
        db = _read_local()
        db.setdefault(collection, {}).setdefault(doc_id, {}).update(fields)
        _write_local(db)


def _delete(collection, doc_id):
    if _backend() == "firestore":
        _fs().collection(collection).document(doc_id).delete()
        return
    with _lock:
        db = _read_local()
        db.get(collection, {}).pop(doc_id, None)
        _write_local(db)


# ---------------------------------------------------------------- counters
def bump_stat(name, amount=1):
    """Adds to a counter in stats/global. Never raises (stats must not break the app)."""
    try:
        if _backend() == "firestore":
            from google.cloud import firestore
            _fs().collection("stats").document("global").set(
                {name: firestore.Increment(amount)}, merge=True)
        else:
            with _lock:
                db = _read_local()
                g = db.setdefault("stats", {}).setdefault("global", {})
                g[name] = int(g.get(name, 0)) + amount
                _write_local(db)
    except Exception:
        pass


def get_stats():
    return _get("stats", "global") or {}


# ---------------------------------------------------------------- users
EMAIL_RE = r"[^@\s]+@[^@\s]+\.[^@\s]+"
USERNAME_RE = r"[a-z0-9_-]{3,30}"
MIN_PASSWORD = 6
_recent_sends = {}          # email hash -> time of last code email (in memory)


def _hash_pin(pin, salt):
    return hashlib.sha256((salt + pin).encode("utf-8")).hexdigest()


def _clean_username(username):
    return (username or "").strip().lower()


def normalize_email(email):
    return (email or "").strip().lower()


def valid_email(email):
    return bool(re.fullmatch(EMAIL_RE, normalize_email(email)))


def mask_email(email):
    email = normalize_email(email)
    if "@" not in email:
        return ""
    local, domain = email.split("@", 1)
    return local[:2] + "***@" + domain


def _email_id(email):
    return hashlib.sha256(normalize_email(email).encode("utf-8")).hexdigest()


def is_admin_name(username):
    return bool(admin_username()) and _clean_username(username) == admin_username()


def throttle_email(email, seconds=60):
    """True if we may send another code to this address now (stops inbox spam)."""
    key, now = _email_id(email), time.time()
    with _lock:
        for k in [k for k, t in _recent_sends.items() if now - t > 3600]:
            del _recent_sends[k]
        if now - _recent_sends.get(key, 0) < seconds:
            return False
        _recent_sends[key] = now
        return True


def _unpack(doc):
    """User data is stored as one JSON string, so any key names are safe."""
    doc = dict(doc)
    try:
        doc["data"] = json.loads(doc.get("data_json") or "{}")
    except Exception:
        doc["data"] = {}
    return doc


def _record_login(name, doc, is_new):
    try:
        now = _now()
        fields = {"last_login": now, "login_count": int(doc.get("login_count", 0)) + 1}
        if is_new:
            fields["created_at"] = now
        _merge("users", name, fields)
        doc.update(fields)
        bump_stat("logins")
        if is_new:
            bump_stat("signups")
    except Exception:
        pass


def find_username_by_email(email):
    d = _get("emails", _email_id(email)) if valid_email(email) else None
    return d.get("username") if d else None


def check_new_account(username, password, email):
    """Returns an error message, or None if everything is fine."""
    name = _clean_username(username)
    if not re.fullmatch(USERNAME_RE, name):
        return "Username must be 3-30 letters, numbers, - or _."
    if is_admin_name(name):
        return "That username is reserved."
    if len(password or "") < MIN_PASSWORD:
        return f"Password must be at least {MIN_PASSWORD} characters."
    if not valid_email(email):
        return "Please enter a valid email address."
    if _get("users", name) is not None:
        return "That username is already taken."
    if find_username_by_email(email):
        return "That email is already registered. Use 'Forgot password' instead."
    return None


def create_account(username, password, email):
    """Returns (ok, message, user_doc)."""
    err = check_new_account(username, password, email)
    if err:
        return False, err, None
    name, email = _clean_username(username), normalize_email(email)
    salt = secrets.token_hex(8)
    doc = {"salt": salt, "pin_hash": _hash_pin(password, salt), "token": secrets.token_hex(16),
           "data_json": "{}", "email": email}
    _merge("users", name, doc)
    _merge("emails", _email_id(email), {"username": name})
    _record_login(name, doc, True)
    return True, "Account created!", _unpack(doc)


def login(username, password):
    """Returns (ok, message, user_doc). The admin account is protected by ADMIN_PASSWORD."""
    name, password = _clean_username(username), password or ""
    fail = (False, "Wrong username or password.", None)
    if not re.fullmatch(USERNAME_RE, name) or not password:
        return fail
    if is_admin_name(name):
        admin_pw = _env("ADMIN_PASSWORD")
        if not admin_pw:
            return False, "The admin account is not configured yet.", None
        if not _eq(password, admin_pw):
            return fail
        doc = _get("users", name)
        if doc is None:
            salt = secrets.token_hex(8)
            doc = {"salt": salt, "pin_hash": _hash_pin(password, salt),
                   "token": secrets.token_hex(16), "data_json": "{}"}
            _merge("users", name, doc)
            _record_login(name, doc, True)
            return True, "Welcome, admin!", _unpack(doc)
        _record_login(name, doc, False)
        return True, "Welcome back!", _unpack(doc)

    doc = _get("users", name)
    if doc is None or not _eq(_hash_pin(password, doc["salt"]), doc["pin_hash"]):
        return fail
    _record_login(name, doc, False)
    return True, "Welcome back!", _unpack(doc)


def set_password(username, new_password):
    """Used by 'Forgot password'. Also signs out other devices (new token)."""
    name = _clean_username(username)
    if is_admin_name(name):
        return False, "The admin password is changed in the app settings."
    if len(new_password or "") < MIN_PASSWORD:
        return False, f"Password must be at least {MIN_PASSWORD} characters."
    if _get("users", name) is None:
        return False, "Account not found."
    salt = secrets.token_hex(8)
    _merge("users", name, {"salt": salt, "pin_hash": _hash_pin(new_password, salt),
                           "token": secrets.token_hex(16)})
    return True, "Password updated."


def set_email(username, email):
    """Adds or changes the recovery email of a logged-in user."""
    name, email = _clean_username(username), normalize_email(email)
    if not valid_email(email):
        return False, "Please enter a valid email address."
    owner = find_username_by_email(email)
    if owner and owner != name:
        return False, "That email is already used by another account."
    doc = _get("users", name)
    if doc is None:
        return False, "Account not found."
    old = normalize_email(doc.get("email", ""))
    if old and old != email:
        _delete("emails", _email_id(old))
    _merge("users", name, {"email": email})
    _merge("emails", _email_id(email), {"username": name})
    return True, "Recovery email saved."


def login_with_token(username, token):
    """Used after a page refresh: the URL carries ?u=name&t=token."""
    doc = _get("users", _clean_username(username))
    if doc and token and _eq(doc.get("token", ""), token):
        return _unpack(doc)
    return None


def save_user_data(username, data):
    _merge("users", _clean_username(username), {"data_json": json.dumps(data, default=str)})


def list_users():
    """For the admin page: username, created_at, last_login, login_count (no private data)."""
    rows = []
    if _backend() == "firestore":
        query = _fs().collection("users").select(["created_at", "last_login", "login_count", "email"])
        items = [(s.id, s.to_dict() or {}) for s in query.stream()]
    else:
        with _lock:
            items = list(_read_local().get("users", {}).items())
    for uid, d in items:
        rows.append({"username": uid, "created_at": d.get("created_at", ""),
                     "last_login": d.get("last_login", ""), "login_count": int(d.get("login_count", 0)),
                     "has_email": bool(d.get("email"))})
    rows.sort(key=lambda r: r["last_login"], reverse=True)
    return rows


# ---------------------------------------------------------------- feedback
def add_feedback(username, rating, message, email="", page=""):
    fid = secrets.token_urlsafe(8)
    _merge("feedback", fid, {
        "created_at": _now(), "user": username or "guest", "rating": int(rating),
        "message": (message or "")[:2000], "email": (email or "")[:200], "page": page or ""})
    bump_stat("feedback_count")
    return fid


def list_feedback(limit=500):
    """Newest first. Only the admin page calls this."""
    if _backend() == "firestore":
        from google.cloud import firestore
        query = (_fs().collection("feedback")
                 .order_by("created_at", direction=firestore.Query.DESCENDING).limit(limit))
        items = [(s.id, s.to_dict() or {}) for s in query.stream()]
    else:
        with _lock:
            items = list(_read_local().get("feedback", {}).items())
    rows = [{"id": fid, "created_at": d.get("created_at", ""), "user": d.get("user", ""),
             "rating": d.get("rating", 0), "message": d.get("message", ""),
             "email": d.get("email", ""), "page": d.get("page", "")} for fid, d in items]
    rows.sort(key=lambda r: r["created_at"], reverse=True)
    return rows[:limit]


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
