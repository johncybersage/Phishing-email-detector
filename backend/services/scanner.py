"""
Main scan orchestrator: ties all services together.
"""
from __future__ import annotations
import uuid
import json
import re
from datetime import datetime

from services.email_parser import parse_email
from services.header_analyzer import analyze_headers
from services.content_analyzer import analyze_content
from services.url_analyzer import analyze_urls
from services.attachment_analyzer import analyze_attachments
from services.ml_predictor import predict
from services.risk_scorer import calculate_risk_score, build_threats_list, build_recommendations
from services.report_generator import generate_pdf_report
from schemas import ScanResult


def _highlight_text(text: str, keywords: list[str]) -> str:
    """Wrap suspicious keywords with <mark> tags."""
    for kw in keywords:
        pattern = re.compile(re.escape(kw), re.IGNORECASE)
        text = pattern.sub(f'<mark class="highlight">{kw}</mark>', text)
    return text[:3000]  # cap for frontend


async def run_scan(raw_email: str) -> ScanResult:
    scan_id = str(uuid.uuid4())

    # 1. Parse
    parsed = parse_email(raw_email)

    # 2. Parallel analysis
    header = analyze_headers(parsed)
    content = analyze_content(parsed.text_body, parsed.html_body, parsed.raw_urls)
    urls = await analyze_urls(parsed.raw_urls)
    attachments = analyze_attachments(parsed.attachments)

    # 3. ML prediction
    ml = predict(parsed.text_body)

    # 4. Risk scoring
    risk_score, risk_level = calculate_risk_score(header, content, urls, attachments, ml)

    # 5. Threats + recommendations
    threats = build_threats_list(header, content, urls, attachments)
    recommendations = build_recommendations(risk_level, threats)

    # 6. Highlighted text
    highlight_words = content.suspicious_keywords + [f["word"] for f in ml.top_features[:5]]
    highlighted = _highlight_text(parsed.text_body, highlight_words)

    result = ScanResult(
        scan_id=scan_id,
        subject=parsed.subject,
        sender=parsed.sender,
        prediction=ml.prediction,
        confidence=ml.confidence,
        risk_score=risk_score,
        risk_level=risk_level,
        header_analysis=header,
        content_analysis=content,
        urls=urls,
        attachments=attachments,
        ml_result=ml,
        threats=threats,
        recommendations=recommendations,
        highlighted_text=highlighted,
        created_at=datetime.utcnow(),
    )

    return result
