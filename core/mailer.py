"""
mailer.py - sends emails. Two options (Brevo is recommended, no credit card needed):

  1) Brevo API (recommended). Settings:
       BREVO_API_KEY   the API key from Brevo (can only be used for Brevo, and you can delete it any time)
       EMAIL_SENDER    the sender address you verified inside Brevo
  2) Gmail/other SMTP (optional fallback). Settings:
       EMAIL_SENDER + EMAIL_APP_PASSWORD  (a Google "App password")

Other settings:
  FEEDBACK_NOTIFY_EMAIL  your own address: you get an email for every new feedback
  EMAIL_DEV_MODE=1       local testing only: shows codes on screen instead of emailing them
"""
import json
import smtplib
import ssl
import urllib.error
import urllib.request
from email.message import EmailMessage

from core.storage import setting

BREVO_URL = "https://api.brevo.com/v3/smtp/email"
SENDER_NAME = "CareerCompass AI"


def _sender():
    return setting("EMAIL_SENDER").strip()


def _brevo_key():
    return setting("BREVO_API_KEY").strip()


def configured():
    """True when a provider is set up and we can really send emails."""
    return bool(_sender() and (_brevo_key() or setting("EMAIL_APP_PASSWORD").strip()))


def dev_mode():
    return setting("EMAIL_DEV_MODE").strip() == "1"


def _send_brevo(to, subject, body, reply_to):
    payload = {"sender": {"name": SENDER_NAME, "email": _sender()},
               "to": [{"email": to}], "subject": subject, "textContent": body}
    if reply_to:
        payload["replyTo"] = {"email": reply_to}
    request = urllib.request.Request(
        BREVO_URL, data=json.dumps(payload).encode("utf-8"), method="POST",
        headers={"accept": "application/json", "content-type": "application/json",
                 "api-key": _brevo_key()})
    try:
        with urllib.request.urlopen(request, timeout=20) as response:
            response.read()
    except urllib.error.HTTPError as e:
        detail = e.read().decode("utf-8", "ignore")[:300]
        raise RuntimeError(f"Brevo error {e.code}: {detail}") from e


def _send_smtp(to, subject, body, reply_to):
    sender = _sender()
    password = setting("EMAIL_APP_PASSWORD").replace(" ", "")
    host = setting("EMAIL_SMTP_HOST", "smtp.gmail.com").strip()
    port = int(setting("EMAIL_SMTP_PORT", "465"))
    msg = EmailMessage()
    msg["From"] = f"{SENDER_NAME} <{sender}>"
    msg["To"] = to
    msg["Subject"] = subject
    if reply_to:
        msg["Reply-To"] = reply_to
    msg.set_content(body)
    context = ssl.create_default_context()
    if port == 465:
        with smtplib.SMTP_SSL(host, port, context=context, timeout=20) as server:
            server.login(sender, password)
            server.send_message(msg)
    else:
        with smtplib.SMTP(host, port, timeout=20) as server:
            server.starttls(context=context)
            server.login(sender, password)
            server.send_message(msg)


def send(to, subject, body, reply_to=None):
    """Sends one plain-text email. Raises an error with details if it fails."""
    if _brevo_key():
        _send_brevo(to, subject, body, reply_to)
    else:
        _send_smtp(to, subject, body, reply_to)


def notify_owner_of_feedback(rating, message, user, email, page):
    """Emails the app owner about new feedback. Does nothing if not set up. Never raises."""
    owner = setting("FEEDBACK_NOTIFY_EMAIL").strip()
    if not owner or not configured():
        return False
    body = ("New feedback on CareerCompass AI\n\n"
            f"Rating: {rating}/5\n"
            f"From user: {user or 'guest'}\n"
            f"Reply email: {email or '(not given)'}\n"
            f"Page: {page or '-'}\n\n"
            f"Message:\n{message}\n")
    try:
        send(owner, f"New feedback ({rating}/5)", body, reply_to=email or None)
        return True
    except Exception:
        return False
