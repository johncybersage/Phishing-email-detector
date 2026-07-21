"""
Header security analysis: SPF, DKIM, DMARC, spoofing detection.
"""
from __future__ import annotations
import re
from services.email_parser import ParsedEmail
from schemas import HeaderAnalysis


def _parse_spf(spf_header: str) -> str:
    spf_header = spf_header.lower()
    for status in ("pass", "fail", "softfail", "neutral", "none", "permerror", "temperror"):
        if status in spf_header:
            return status
    return "none"


def _parse_dkim(dkim_header: str) -> str:
    if not dkim_header:
        return "none"
    if "pass" in dkim_header.lower():
        return "pass"
    if "fail" in dkim_header.lower():
        return "fail"
    return "present"


def _parse_dmarc(auth_results: str) -> str:
    auth_results = auth_results.lower()
    if "dmarc=pass" in auth_results:
        return "pass"
    if "dmarc=fail" in auth_results:
        return "fail"
    return "none"


def _domains_match(addr1: str, addr2: str) -> bool:
    def domain(a: str) -> str:
        m = re.search(r"@([\w.\-]+)", a)
        return m.group(1).lower() if m else ""
    return domain(addr1) == domain(addr2)


def analyze_headers(parsed: ParsedEmail) -> HeaderAnalysis:
    issues: list[str] = []

    spf = _parse_spf(parsed.received_spf)
    dkim = _parse_dkim(parsed.dkim_signature)
    dmarc = _parse_dmarc(parsed.dmarc)

    # SPF / DKIM / DMARC failures
    if spf in ("fail", "softfail"):
        issues.append(f"SPF {spf}: sender not authorized to send from this domain")
    if dkim == "fail":
        issues.append("DKIM signature verification failed")
    if dmarc == "fail":
        issues.append("DMARC policy check failed")

    # Display name mismatch
    display_name_mismatch = False
    if parsed.display_name:
        # Check if display name contains a different domain than sender
        dn_domain_match = re.search(r"@([\w.\-]+)", parsed.display_name)
        if dn_domain_match:
            dn_domain = dn_domain_match.group(1).lower()
            if dn_domain != parsed.sender_domain:
                display_name_mismatch = True
                issues.append(f"Display name domain '{dn_domain}' differs from sender domain '{parsed.sender_domain}'")

    # Reply-To mismatch
    reply_to_mismatch = False
    if parsed.reply_to and parsed.sender:
        if not _domains_match(parsed.reply_to, parsed.sender):
            reply_to_mismatch = True
            issues.append("Reply-To domain differs from sender domain — possible phishing redirect")

    # Return-Path mismatch
    if parsed.return_path and parsed.sender:
        if not _domains_match(parsed.return_path, parsed.sender):
            issues.append("Return-Path domain differs from sender domain")

    spoofing_detected = display_name_mismatch or reply_to_mismatch or spf in ("fail", "softfail")

    return HeaderAnalysis(
        sender=parsed.sender,
        display_name=parsed.display_name,
        reply_to=parsed.reply_to,
        return_path=parsed.return_path,
        spf=spf,
        dkim=dkim,
        dmarc=dmarc,
        spoofing_detected=spoofing_detected,
        display_name_mismatch=display_name_mismatch,
        reply_to_mismatch=reply_to_mismatch,
        issues=issues,
    )
