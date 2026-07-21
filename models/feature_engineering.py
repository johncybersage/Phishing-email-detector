"""
Feature engineering for phishing email classification.
Extracts TF-IDF features + hand-crafted security features.
"""
from __future__ import annotations
import re
import math
import numpy as np
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from scipy.sparse import hstack, csr_matrix


URGENT_RE = re.compile(
    r"urgent|immediately|act now|expires?|within \d+ hours?|deadline|final notice|action required",
    re.I,
)
CRED_RE = re.compile(
    r"verify your|confirm your|enter your password|update your payment|sign in|log in|security alert",
    re.I,
)
THREAT_RE = re.compile(r"will be suspended|account suspended|legal action|prosecuted|penalty", re.I)
URL_RE = re.compile(r"https?://\S+", re.I)
IP_RE = re.compile(r"\b\d{1,3}(\.\d{1,3}){3}\b")


def _shannon_entropy(s: str) -> float:
    if not s:
        return 0.0
    freq = {c: s.count(c) / len(s) for c in set(s)}
    return -sum(p * math.log2(p) for p in freq.values())


def extract_handcrafted(texts: list[str]) -> np.ndarray:
    """Return (n_samples, n_features) array of hand-crafted features."""
    rows = []
    for text in texts:
        urls = URL_RE.findall(text)
        rows.append([
            int(bool(URGENT_RE.search(text))),
            int(bool(CRED_RE.search(text))),
            int(bool(THREAT_RE.search(text))),
            len(urls),
            int(any(IP_RE.search(u) for u in urls)),
            round(_shannon_entropy(text[:500]), 3),
            int("http://" in text.lower()),          # non-HTTPS link
            text.lower().count("click here"),
            text.lower().count("free"),
            text.lower().count("winner"),
            int(bool(re.search(r"<form", text, re.I))),
            int(bool(re.search(r"<script", text, re.I))),
            len(text),
            text.count("!"),
            sum(1 for w in text.split() if w.isupper() and len(w) > 2),
        ])
    return np.array(rows, dtype=float)


def build_feature_matrix(texts: list[str], vectorizer: TfidfVectorizer | None = None, fit: bool = False):
    """
    Returns (sparse_matrix, vectorizer, feature_names).
    If fit=True, fits the vectorizer on texts.
    """
    if fit or vectorizer is None:
        vectorizer = TfidfVectorizer(
            max_features=10_000,
            ngram_range=(1, 2),
            sublinear_tf=True,
            strip_accents="unicode",
            analyzer="word",
            token_pattern=r"\b[a-zA-Z][a-zA-Z0-9]{1,}\b",
            min_df=2,
        )
        tfidf = vectorizer.fit_transform(texts)
    else:
        tfidf = vectorizer.transform(texts)

    hand = csr_matrix(extract_handcrafted(texts))
    X = hstack([tfidf, hand])

    tfidf_names = vectorizer.get_feature_names_out().tolist()
    hand_names = [
        "urgent", "credential", "threat", "url_count", "ip_in_url",
        "entropy", "http_link", "click_here", "free_count", "winner_count",
        "has_form", "has_script", "text_len", "exclamation_count", "caps_words",
    ]
    feature_names = tfidf_names + hand_names

    return X, vectorizer, feature_names
