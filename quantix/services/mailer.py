"""Outgoing email. Uses the Resend HTTPS API when RESEND_API_KEY is set, otherwise SMTP.
Without either, nothing is sent and the app runs in demo mode (codes appear on screen).
"""

import os
import smtplib
from email.message import EmailMessage

import httpx


def configured() -> bool:
    return bool(os.getenv("RESEND_API_KEY") or os.getenv("SMTP_HOST"))


def _sender() -> str:
    return (
        os.getenv("MAIL_FROM")
        or os.getenv("SMTP_FROM")
        or os.getenv("SMTP_USER")
        or "no-reply@quantix.local"
    )


def _send_resend(to: str, subject: str, body: str) -> bool:
    reply = httpx.post(
        "https://api.resend.com/emails",
        headers={"Authorization": f"Bearer {os.environ['RESEND_API_KEY']}"},
        json={"from": _sender(), "to": [to], "subject": subject, "text": body},
        timeout=10,
    )
    return reply.status_code < 300


def _send_smtp(to: str, subject: str, body: str) -> None:
    message = EmailMessage()
    message["From"], message["To"], message["Subject"] = _sender(), to, subject
    message.set_content(body)
    host, port = os.environ["SMTP_HOST"], int(os.getenv("SMTP_PORT", "587"))
    with (
        smtplib.SMTP_SSL(host, port, timeout=10)
        if port == 465
        else smtplib.SMTP(host, port, timeout=10)
    ) as smtp:
        if port != 465:
            smtp.starttls()
        if os.getenv("SMTP_USER"):
            smtp.login(os.environ["SMTP_USER"], os.getenv("SMTP_PASSWORD", ""))
        smtp.send_message(message)


def send(to: str, subject: str, body: str) -> bool:
    """Returns True when the message was handed to the mail provider."""
    if not configured():
        return False
    try:
        if os.getenv("RESEND_API_KEY"):
            return _send_resend(to, subject, body)
        _send_smtp(to, subject, body)
    except (OSError, smtplib.SMTPException, httpx.HTTPError):
        return False
    return True
