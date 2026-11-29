import html
import logging
import os
import re
from typing import Any, Dict, Tuple

import httpx

logger = logging.getLogger(__name__)
if not logger.handlers:
    _handler = logging.StreamHandler()
    _handler.setFormatter(logging.Formatter("%(asctime)s %(levelname)s %(name)s %(message)s"))
    logger.addHandler(_handler)
    logger.setLevel(logging.INFO)

_EMAIL_ADDR_RE = re.compile(r"^\s*(?P<name>[^<]+?)\s*<(?P<email>[^>]+)>\s*$")


def _parse_sender(raw_from: str) -> Tuple[str, str]:
    match = _EMAIL_ADDR_RE.match(raw_from or "")
    if match:
        return match.group("name").strip().strip('"'), match.group("email").strip()
    addr = (raw_from or "").strip() or "noreply@myactivities.app"
    return "MyActivities", addr


async def send_password_reset_email(to_email: str, reset_url: str) -> None:
    """Send a password reset link via Brevo or Resend REST APIs (no SMTP required)."""
    brevo_key = os.getenv("BREVO_API_KEY", "").strip()
    resend_key = os.getenv("RESEND_API_KEY", "").strip()
    subject = "Reset your MyActivities password"
    safe_url = html.escape(reset_url, quote=True)
    text_body = (
        "You requested a password reset for your MyActivities account.\n\n"
        f"Reset your password (link expires in 15 minutes):\n{reset_url}\n\n"
        "If you did not request this, you can safely ignore this email."
    )
    html_body = (
        "<p>You requested a password reset for your MyActivities account.</p>"
        f'<p><a href="{safe_url}">Reset your password</a> (expires in 15 minutes).</p>'
        "<p>If you did not request this, you can safely ignore this email.</p>"
    )

    endpoint = ""
    headers: Dict[str, str] = {"Content-Type": "application/json"}
    payload: Dict[str, Any] = {}

    if brevo_key:
        sender_name, sender_email = _parse_sender(os.getenv("EMAIL_FROM", ""))
        endpoint = "https://api.brevo.com/v3/smtp/email"
        headers["api-key"] = brevo_key
        payload = {
            "sender": {"name": sender_name, "email": sender_email},
            "to": [{"email": to_email}],
            "subject": subject,
            "textContent": text_body,
            "htmlContent": html_body,
        }
    elif resend_key:
        from_header = os.getenv("EMAIL_FROM", "").strip() or "MyActivities <onboarding@resend.dev>"
        endpoint = "https://api.resend.com/emails"
        headers["Authorization"] = f"Bearer {resend_key}"
        payload = {
            "from": from_header,
            "to": [to_email],
            "subject": subject,
            "text": text_body,
            "html": html_body,
        }

    if endpoint:
        async with httpx.AsyncClient(timeout=10.0) as client:
            resp = await client.post(endpoint, headers=headers, json=payload)
            resp.raise_for_status()
        return

    is_prod = os.getenv("ENV", "").lower() == "production" or bool(os.getenv("VERCEL"))
    if is_prod:
        logger.warning("Password reset requested in production without BREVO_API_KEY or RESEND_API_KEY configured.")
    else:
        logger.info("Dev password reset link for %s: %s", to_email, reset_url)
