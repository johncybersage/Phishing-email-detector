"""
Email parser: extracts headers, body (text + HTML), attachments.
"""
from __future__ import annotations
import email
import re
from email import policy
from email.message import EmailMessage
from dataclasses import dataclass, field
from bs4 import BeautifulSoup


@dataclass
class ParsedEmail:
    subject: str = ""
    sender: str = ""
    display_name: str = ""
    sender_domain: str = ""
    reply_to: str = ""
    return_path: str = ""
    received_spf: str = ""
    dkim_signature: str = ""
    dmarc: str = ""
    message_id: str = ""
    date: str = ""
    text_body: str = ""
    html_body: str = ""
    all_headers: dict = field(default_factory=dict)
    attachments: list[dict] = field(default_factory=list)
    raw_urls: list[str] = field(default_factory=list)


def _extract_domain(addr: str) -> str:
    m = re.search(r"@([\w.\-]+)", addr)
    return m.group(1).lower() if m else ""


def _extract_urls(text: str) -> list[str]:
    pattern = r'https?://[^\s<>"\')\]]+|www\.[^\s<>"\')\]]+'
    return list(set(re.findall(pattern, text, re.IGNORECASE)))


def parse_email(raw: str) -> ParsedEmail:
    """Parse raw email string into structured ParsedEmail."""
    try:
        msg: EmailMessage = email.message_from_string(raw, policy=policy.default)
    except Exception:
        msg = email.message_from_string(raw)

    parsed = ParsedEmail()

    # ── Headers ──────────────────────────────────────────────────────────────
    parsed.subject = str(msg.get("Subject", ""))
    raw_from = str(msg.get("From", ""))
    parsed.sender = raw_from

    # Extract display name and email address
    name_match = re.match(r'^"?([^"<]+)"?\s*<([^>]+)>', raw_from)
    if name_match:
        parsed.display_name = name_match.group(1).strip()
        parsed.sender = name_match.group(2).strip()
    else:
        parsed.display_name = ""
        parsed.sender = raw_from.strip()

    parsed.sender_domain = _extract_domain(parsed.sender)
    parsed.reply_to = str(msg.get("Reply-To", ""))
    parsed.return_path = str(msg.get("Return-Path", ""))
    parsed.received_spf = str(msg.get("Received-SPF", ""))
    parsed.dkim_signature = str(msg.get("DKIM-Signature", ""))
    parsed.dmarc = str(msg.get("Authentication-Results", ""))
    parsed.message_id = str(msg.get("Message-ID", ""))
    parsed.date = str(msg.get("Date", ""))

    parsed.all_headers = {k: str(v) for k, v in msg.items()}

    # ── Body ─────────────────────────────────────────────────────────────────
    if msg.is_multipart():
        for part in msg.walk():
            ct = part.get_content_type()
            cd = str(part.get("Content-Disposition", ""))
            if "attachment" in cd:
                parsed.attachments.append({
                    "filename": part.get_filename() or "unknown",
                    "content_type": ct,
                    "size": len(part.get_payload(decode=True) or b""),
                })
                continue
            if ct == "text/plain" and not parsed.text_body:
                try:
                    parsed.text_body = part.get_payload(decode=True).decode("utf-8", errors="replace")
                except Exception:
                    parsed.text_body = str(part.get_payload())
            elif ct == "text/html" and not parsed.html_body:
                try:
                    parsed.html_body = part.get_payload(decode=True).decode("utf-8", errors="replace")
                except Exception:
                    parsed.html_body = str(part.get_payload())
    else:
        payload = msg.get_payload(decode=True)
        if payload:
            body = payload.decode("utf-8", errors="replace")
        else:
            body = str(msg.get_payload())

        if msg.get_content_type() == "text/html":
            parsed.html_body = body
        else:
            parsed.text_body = body

    # If only HTML, extract text from it
    if parsed.html_body and not parsed.text_body:
        soup = BeautifulSoup(parsed.html_body, "lxml")
        parsed.text_body = soup.get_text(separator=" ", strip=True)

    # ── URLs ─────────────────────────────────────────────────────────────────
    combined = parsed.text_body + " " + parsed.html_body
    parsed.raw_urls = _extract_urls(combined)

    return parsed
