"""
notifier.py — dispatch change notifications via various channels.
"""

import os
from datetime import datetime


def notify(name: str, old: str, new: str, method: str = "console") -> None:
    """Dispatch a change notification using the specified method."""
    if method == "console":
        _notify_console(name, old, new)
    elif method == "email":
        _notify_email(name, old, new)
    elif method == "telegram":
        _notify_telegram(name, old, new)
    else:
        _notify_console(name, old, new)


def _notify_console(name: str, old: str, new: str) -> None:
    ts = datetime.now().strftime("%H:%M:%S")
    print(f"[{ts}] CHANGE DETECTED — {name}: '{old}' → '{new}'")


def _notify_email(name: str, old: str, new: str) -> None:
    """
    Email notification stub via smtplib.
    Set SMTP_HOST, SMTP_USER, SMTP_PASS, NOTIFY_EMAIL in environment to enable.
    """
    host = os.getenv("SMTP_HOST")
    user = os.getenv("SMTP_USER")
    password = os.getenv("SMTP_PASS")
    recipient = os.getenv("NOTIFY_EMAIL")

    if not all([host, user, password, recipient]):
        print(
            f"[email stub] Change on '{name}': '{old}' → '{new}'. "
            "Set SMTP_HOST / SMTP_USER / SMTP_PASS / NOTIFY_EMAIL to send real emails."
        )
        return

    import smtplib
    from email.mime.text import MIMEText

    body = f"Change detected on: {name}\n\nOld value: {old}\nNew value: {new}"
    msg = MIMEText(body)
    msg["Subject"] = f"[web-monitor] Change: {name}"
    msg["From"] = user
    msg["To"] = recipient

    try:
        with smtplib.SMTP(host, 587) as server:
            server.starttls()
            server.login(user, password)
            server.sendmail(user, [recipient], msg.as_string())
    except Exception as exc:
        print(f"[email error] Failed to send notification: {exc}")


def _notify_telegram(name: str, old: str, new: str) -> None:
    """
    Telegram notification stub via Bot API.
    Set TELEGRAM_TOKEN and TELEGRAM_CHAT_ID in environment to enable.

    Extension point:
        import requests
        token = os.getenv("TELEGRAM_TOKEN")
        chat_id = os.getenv("TELEGRAM_CHAT_ID")
        text = f"Change on {name}: {old} → {new}"
        requests.post(f"https://api.telegram.org/bot{token}/sendMessage",
                      json={"chat_id": chat_id, "text": text})
    """
    token = os.getenv("TELEGRAM_TOKEN")
    chat_id = os.getenv("TELEGRAM_CHAT_ID")

    if not all([token, chat_id]):
        print(
            f"[telegram stub] Change on '{name}': '{old}' → '{new}'. "
            "Set TELEGRAM_TOKEN / TELEGRAM_CHAT_ID to send real messages."
        )
        return

    try:
        import requests as req
        text = f"[web-monitor] Change on {name}:\n{old} → {new}"
        req.post(
            f"https://api.telegram.org/bot{token}/sendMessage",
            json={"chat_id": chat_id, "text": text},
            timeout=5,
        )
    except Exception as exc:
        print(f"[telegram error] Failed to send notification: {exc}")
