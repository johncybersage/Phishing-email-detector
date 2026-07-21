"""
Pydantic schemas for request/response validation.
"""
from __future__ import annotations
from datetime import datetime
from typing import Any
from pydantic import BaseModel, Field


# ── Request ──────────────────────────────────────────────────────────────────

class EmailScanRequest(BaseModel):
    raw_email: str = Field(..., min_length=10, description="Raw email text or headers+body")


# ── Sub-results ───────────────────────────────────────────────────────────────

class HeaderAnalysis(BaseModel):
    sender: str
    display_name: str
    reply_to: str
    return_path: str
    spf: str        # pass | fail | neutral | none
    dkim: str
    dmarc: str
    spoofing_detected: bool
    display_name_mismatch: bool
    reply_to_mismatch: bool
    issues: list[str]


class URLResult(BaseModel):
    url: str
    is_https: bool
    domain: str
    is_ip_address: bool
    is_shortener: bool
    is_typosquatting: bool
    entropy: float
    virustotal_malicious: int | None = None
    phishtank_hit: bool = False
    openphish_hit: bool = False
    blacklisted: bool
    risk: str   # safe | suspicious | malicious


class AttachmentResult(BaseModel):
    filename: str
    extension: str
    is_executable: bool
    is_zip: bool
    is_macro_enabled: bool
    risk: str


class ContentAnalysis(BaseModel):
    urgent_language: bool
    credential_request: bool
    threatening_language: bool
    fake_login_request: bool
    grammar_score: float        # 0-1, lower = worse
    suspicious_keywords: list[str]
    has_html_form: bool
    has_javascript: bool
    has_tracking_pixel: bool
    has_hidden_urls: bool
    unicode_attack: bool
    homograph_attack: bool


class MLResult(BaseModel):
    model_config = {"protected_namespaces": ()}
    model_used: str
    prediction: str             # phishing | legitimate
    confidence: float
    top_features: list[dict[str, Any]]


class ScanResult(BaseModel):
    scan_id: str
    subject: str
    sender: str
    prediction: str
    confidence: float
    risk_score: float
    risk_level: str
    header_analysis: HeaderAnalysis
    content_analysis: ContentAnalysis
    urls: list[URLResult]
    attachments: list[AttachmentResult]
    ml_result: MLResult
    threats: list[str]
    recommendations: list[str]
    highlighted_text: str
    created_at: datetime


# ── History / Stats ───────────────────────────────────────────────────────────

class ScanSummary(BaseModel):
    scan_id: str
    subject: str
    sender: str
    prediction: str
    risk_level: str
    confidence: float
    risk_score: float
    threats_found: int
    created_at: datetime

    model_config = {"from_attributes": True}


class StatsResponse(BaseModel):
    total_scans: int
    phishing_count: int
    legitimate_count: int
    avg_confidence: float
    risk_distribution: dict[str, int]
    top_keywords: list[dict[str, Any]]
    top_domains: list[dict[str, Any]]
    daily_scans: list[dict[str, Any]]
