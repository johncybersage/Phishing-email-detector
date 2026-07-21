"""
URL analysis: entropy, typosquatting, IP detection, shortener detection,
blacklist lookup, optional VirusTotal / PhishTank / OpenPhish checks.
"""
from __future__ import annotations
import math
import re
import asyncio
from urllib.parse import urlparse
import tldextract
import httpx
from config import get_settings
from schemas import URLResult

settings = get_settings()

# Known URL shorteners
URL_SHORTENERS = {
    "bit.ly", "tinyurl.com", "t.co", "goo.gl", "ow.ly", "buff.ly",
    "short.link", "rb.gy", "cutt.ly", "is.gd", "v.gd", "tiny.cc",
    "shorte.st", "adf.ly", "bc.vc", "clk.sh",
}

# Legitimate brands commonly spoofed
LEGIT_BRANDS = [
    "paypal", "amazon", "google", "microsoft", "apple", "facebook",
    "netflix", "instagram", "twitter", "linkedin", "dropbox", "chase",
    "wellsfargo", "bankofamerica", "citibank", "irs", "fedex", "ups", "dhl",
]

# Simple static blacklist (extend with real feeds)
STATIC_BLACKLIST = {
    "phishing-site.com", "malware-download.net", "fake-paypal.com",
    "secure-login-verify.com", "account-verify-now.com",
}


def _shannon_entropy(s: str) -> float:
    if not s:
        return 0.0
    freq = {c: s.count(c) / len(s) for c in set(s)}
    return -sum(p * math.log2(p) for p in freq.values())


def _is_ip_address(host: str) -> bool:
    return bool(re.match(r"^\d{1,3}(\.\d{1,3}){3}$", host))


def _is_typosquatting(domain: str) -> bool:
    domain_lower = domain.lower()
    for brand in LEGIT_BRANDS:
        if brand in domain_lower and domain_lower != brand + ".com":
            return True
        # Levenshtein distance ≤ 2 for short brands
        if _levenshtein(domain_lower.split(".")[0], brand) <= 2 and brand not in domain_lower:
            return True
    return False


def _levenshtein(a: str, b: str) -> int:
    if len(a) < len(b):
        a, b = b, a
    prev = list(range(len(b) + 1))
    for i, ca in enumerate(a):
        curr = [i + 1]
        for j, cb in enumerate(b):
            curr.append(min(prev[j + 1] + 1, curr[j] + 1, prev[j] + (ca != cb)))
        prev = curr
    return prev[-1]


async def _virustotal_check(url: str) -> int | None:
    if not settings.VIRUSTOTAL_API_KEY:
        return None
    try:
        import base64
        url_id = base64.urlsafe_b64encode(url.encode()).decode().rstrip("=")
        async with httpx.AsyncClient(timeout=10) as client:
            r = await client.get(
                f"https://www.virustotal.com/api/v3/urls/{url_id}",
                headers={"x-apikey": settings.VIRUSTOTAL_API_KEY},
            )
            if r.status_code == 200:
                data = r.json()
                return data["data"]["attributes"]["last_analysis_stats"].get("malicious", 0)
    except Exception:
        pass
    return None


async def _phishtank_check(url: str) -> bool:
    if not settings.PHISHTANK_API_KEY:
        return False
    try:
        async with httpx.AsyncClient(timeout=10) as client:
            r = await client.post(
                "https://checkurl.phishtank.com/checkurl/",
                data={"url": url, "format": "json", "app_key": settings.PHISHTANK_API_KEY},
            )
            if r.status_code == 200:
                return r.json().get("results", {}).get("in_database", False)
    except Exception:
        pass
    return False


async def analyze_url(url: str) -> URLResult:
    parsed = urlparse(url if url.startswith("http") else "http://" + url)
    host = parsed.netloc or parsed.path.split("/")[0]
    ext = tldextract.extract(url)
    domain = f"{ext.domain}.{ext.suffix}" if ext.suffix else ext.domain

    is_https = parsed.scheme == "https"
    is_ip = _is_ip_address(host)
    is_shortener = domain in URL_SHORTENERS
    is_typo = _is_typosquatting(domain)
    entropy = round(_shannon_entropy(url), 3)
    blacklisted = domain in STATIC_BLACKLIST

    vt_malicious, pt_hit = await asyncio.gather(
        _virustotal_check(url),
        _phishtank_check(url),
    )

    # OpenPhish: simple feed check (cached in memory by threat_intel service)
    openphish_hit = False  # populated by threat_intel layer

    # Risk classification
    risk_score = 0
    if not is_https:
        risk_score += 1
    if is_ip:
        risk_score += 2
    if is_shortener:
        risk_score += 1
    if is_typo:
        risk_score += 3
    if blacklisted:
        risk_score += 4
    if pt_hit:
        risk_score += 4
    if vt_malicious and vt_malicious > 2:
        risk_score += 3
    if entropy > 4.5:
        risk_score += 1

    if risk_score == 0:
        risk = "safe"
    elif risk_score <= 2:
        risk = "suspicious"
    else:
        risk = "malicious"

    return URLResult(
        url=url,
        is_https=is_https,
        domain=domain,
        is_ip_address=is_ip,
        is_shortener=is_shortener,
        is_typosquatting=is_typo,
        entropy=entropy,
        virustotal_malicious=vt_malicious,
        phishtank_hit=pt_hit,
        openphish_hit=openphish_hit,
        blacklisted=blacklisted,
        risk=risk,
    )


async def analyze_urls(urls: list[str]) -> list[URLResult]:
    return await asyncio.gather(*[analyze_url(u) for u in urls[:20]])  # cap at 20
