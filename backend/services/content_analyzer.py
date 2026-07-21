"""
Content analysis: suspicious keywords, urgent language, credential harvesting,
HTML form detection, JavaScript, tracking pixels, unicode/homograph attacks.
"""
from __future__ import annotations
import re
import math
import unicodedata
from bs4 import BeautifulSoup
from schemas import ContentAnalysis

# ── Keyword lists ─────────────────────────────────────────────────────────────

URGENT_PATTERNS = [
    r"\burgent\b", r"\bimmediately\b", r"\bact now\b", r"\bexpires?\b",
    r"\bwithin \d+ hours?\b", r"\bwithin \d+ days?\b", r"\bdeadline\b",
    r"\blast chance\b", r"\bfinal notice\b", r"\baction required\b",
    r"\bresponse required\b", r"\btime.sensitive\b",
]

CREDENTIAL_PATTERNS = [
    r"\bverify your (account|identity|email|password)\b",
    r"\bconfirm your (account|identity|email|password)\b",
    r"\benter your (password|credentials|login|username)\b",
    r"\bupdate your (payment|billing|account|credit card)\b",
    r"\bsign in\b", r"\blog in\b", r"\bclick here to (verify|confirm|update|login)\b",
    r"\byour account (has been|will be) (suspended|locked|disabled|terminated)\b",
    r"\bsecurity alert\b", r"\bunusual (activity|sign.in|login)\b",
]

THREATENING_PATTERNS = [
    r"\bwill be (suspended|terminated|deleted|closed|disabled)\b",
    r"\baccount (suspended|terminated|deleted|closed|disabled)\b",
    r"\blegal action\b", r"\blaw enforcement\b", r"\bpolice\b",
    r"\bprosecuted\b", r"\bpenalty\b", r"\bfine of\b",
]

FAKE_LOGIN_PATTERNS = [
    r"\bclick (here|below|the link) to (login|log in|sign in|verify|confirm)\b",
    r"\bsecure (login|portal|page)\b",
    r"\bofficial (website|portal|page)\b",
]

SUSPICIOUS_KEYWORDS = [
    "free", "winner", "won", "prize", "lottery", "claim", "reward",
    "bitcoin", "crypto", "investment", "profit", "guaranteed",
    "no risk", "100%", "limited offer", "exclusive deal",
    "bank account", "wire transfer", "western union", "moneygram",
    "nigerian", "inheritance", "million dollars",
    "weight loss", "diet pill", "enlargement",
    "pharmacy", "prescription", "medication",
]

# Common lookalike unicode chars used in homograph attacks
HOMOGRAPH_MAP = {
    "а": "a", "е": "e", "о": "o", "р": "p", "с": "c",
    "х": "x", "у": "y", "і": "i", "ѕ": "s",
}


def _match_any(text: str, patterns: list[str]) -> bool:
    t = text.lower()
    return any(re.search(p, t) for p in patterns)


def _find_keywords(text: str) -> list[str]:
    t = text.lower()
    return [kw for kw in SUSPICIOUS_KEYWORDS if kw in t]


def _grammar_score(text: str) -> float:
    """Rough grammar quality heuristic (0=bad, 1=good)."""
    if not text:
        return 1.0
    words = text.split()
    if len(words) < 5:
        return 0.5
    # Penalise excessive caps, repeated punctuation, very short sentences
    caps_ratio = sum(1 for w in words if w.isupper() and len(w) > 2) / len(words)
    repeat_punct = len(re.findall(r"[!?]{2,}", text))
    score = 1.0 - min(caps_ratio * 2, 0.5) - min(repeat_punct * 0.05, 0.3)
    return round(max(0.0, score), 2)


def _has_unicode_attack(text: str) -> bool:
    for ch in text:
        try:
            name = unicodedata.name(ch, "")
            if "CYRILLIC" in name or "GREEK" in name or "LATIN SMALL LETTER" in name:
                if ch in HOMOGRAPH_MAP:
                    return True
        except Exception:
            pass
    return False


def _has_homograph(urls: list[str]) -> bool:
    for url in urls:
        for ch in url:
            if ch in HOMOGRAPH_MAP:
                return True
    return False


def analyze_content(text_body: str, html_body: str, urls: list[str]) -> ContentAnalysis:
    combined = text_body + " " + html_body

    # HTML-specific checks
    has_html_form = False
    has_javascript = False
    has_tracking_pixel = False
    has_hidden_urls = False

    if html_body:
        soup = BeautifulSoup(html_body, "lxml")
        has_html_form = bool(soup.find("form"))
        has_javascript = bool(soup.find("script")) or "javascript:" in html_body.lower()
        # Tracking pixel: 1x1 image
        for img in soup.find_all("img"):
            w = img.get("width", "")
            h = img.get("height", "")
            if str(w) == "1" and str(h) == "1":
                has_tracking_pixel = True
                break
        # Hidden URLs: display:none or visibility:hidden containing links
        for tag in soup.find_all(style=True):
            style = tag.get("style", "").lower()
            if ("display:none" in style.replace(" ", "") or
                    "visibility:hidden" in style.replace(" ", "")):
                if tag.find("a"):
                    has_hidden_urls = True
                    break

    return ContentAnalysis(
        urgent_language=_match_any(combined, URGENT_PATTERNS),
        credential_request=_match_any(combined, CREDENTIAL_PATTERNS),
        threatening_language=_match_any(combined, THREATENING_PATTERNS),
        fake_login_request=_match_any(combined, FAKE_LOGIN_PATTERNS),
        grammar_score=_grammar_score(text_body),
        suspicious_keywords=_find_keywords(combined),
        has_html_form=has_html_form,
        has_javascript=has_javascript,
        has_tracking_pixel=has_tracking_pixel,
        has_hidden_urls=has_hidden_urls,
        unicode_attack=_has_unicode_attack(combined),
        homograph_attack=_has_homograph(urls),
    )
