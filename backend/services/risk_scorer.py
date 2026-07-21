"""
Risk scoring engine: aggregates signals from all analyzers into a 0-100 score
and maps it to a risk level label.
"""
from __future__ import annotations
from schemas import HeaderAnalysis, ContentAnalysis, URLResult, AttachmentResult, MLResult


def calculate_risk_score(
    header: HeaderAnalysis,
    content: ContentAnalysis,
    urls: list[URLResult],
    attachments: list[AttachmentResult],
    ml: MLResult,
) -> tuple[float, str]:
    """Returns (risk_score 0-100, risk_level)."""
    score = 0.0

    # ML prediction (max 35 pts)
    if ml.prediction == "phishing":
        score += ml.confidence * 35
    else:
        score += (1 - ml.confidence) * 10

    # Header issues (max 20 pts)
    if header.spoofing_detected:
        score += 8
    if header.spf in ("fail", "softfail"):
        score += 5
    if header.dkim == "fail":
        score += 4
    if header.dmarc == "fail":
        score += 3

    # Content signals (max 20 pts)
    if content.urgent_language:
        score += 4
    if content.credential_request:
        score += 5
    if content.threatening_language:
        score += 4
    if content.has_html_form:
        score += 3
    if content.has_javascript:
        score += 2
    if content.unicode_attack or content.homograph_attack:
        score += 5
    if content.suspicious_keywords:
        score += min(len(content.suspicious_keywords) * 0.5, 3)

    # URL signals (max 15 pts)
    malicious_urls = sum(1 for u in urls if u.risk == "malicious")
    suspicious_urls = sum(1 for u in urls if u.risk == "suspicious")
    score += min(malicious_urls * 5, 10)
    score += min(suspicious_urls * 1.5, 5)

    # Attachment signals (max 10 pts)
    for att in attachments:
        if att.is_executable:
            score += 10
        elif att.is_macro_enabled:
            score += 7
        elif att.is_zip:
            score += 3

    score = min(round(score, 1), 100.0)

    if score < 20:
        level = "Safe"
    elif score < 40:
        level = "Low Risk"
    elif score < 60:
        level = "Medium Risk"
    elif score < 80:
        level = "High Risk"
    else:
        level = "Critical"

    return score, level


def build_threats_list(
    header: HeaderAnalysis,
    content: ContentAnalysis,
    urls: list[URLResult],
    attachments: list[AttachmentResult],
) -> list[str]:
    threats: list[str] = []
    threats.extend(header.issues)

    if content.urgent_language:
        threats.append("Urgent language detected")
    if content.credential_request:
        threats.append("Credential harvesting phrases detected")
    if content.threatening_language:
        threats.append("Threatening language detected")
    if content.fake_login_request:
        threats.append("Fake login request detected")
    if content.has_html_form:
        threats.append("Embedded HTML form (possible credential capture)")
    if content.has_javascript:
        threats.append("JavaScript found in email body")
    if content.has_tracking_pixel:
        threats.append("Tracking pixel detected")
    if content.has_hidden_urls:
        threats.append("Hidden URLs detected")
    if content.unicode_attack:
        threats.append("Unicode/homograph attack characters detected")
    if content.suspicious_keywords:
        threats.append(f"Suspicious keywords: {', '.join(content.suspicious_keywords[:5])}")

    for url in urls:
        if url.risk == "malicious":
            threats.append(f"Malicious URL: {url.url[:60]}")
        elif url.is_typosquatting:
            threats.append(f"Typosquatting domain: {url.domain}")

    for att in attachments:
        if att.is_executable:
            threats.append(f"Executable attachment: {att.filename}")
        elif att.is_macro_enabled:
            threats.append(f"Macro-enabled Office file: {att.filename}")

    return threats


def build_recommendations(risk_level: str, threats: list[str]) -> list[str]:
    recs = [
        "Do not click any links in this email.",
        "Do not download or open any attachments.",
        "Do not reply or provide personal information.",
        "Report this email to your IT/security team.",
        "Delete the email from your inbox.",
    ]
    if "SPF" in " ".join(threats):
        recs.append("The sender's domain failed SPF authentication — likely spoofed.")
    if "Credential" in " ".join(threats):
        recs.append("Never enter passwords or personal data via email links.")
    if risk_level in ("High Risk", "Critical"):
        recs.append("Mark as phishing and block the sender domain immediately.")
    return recs
