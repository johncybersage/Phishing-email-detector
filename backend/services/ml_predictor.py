"""
ML prediction service: loads the trained phishing classifier and returns
prediction + confidence + top contributing features.
"""
from __future__ import annotations
import os
import joblib
import numpy as np
from schemas import MLResult

MODEL_PATH = os.path.join(os.path.dirname(__file__), "../../models/phishing_detector.pkl")
_model_bundle = None


def _load_model():
    global _model_bundle
    if _model_bundle is None:
        if os.path.exists(MODEL_PATH):
            _model_bundle = joblib.load(MODEL_PATH)
        else:
            _model_bundle = {}
    return _model_bundle


def predict(text: str) -> MLResult:
    bundle = _load_model()

    if not bundle:
        # Fallback: rule-based heuristic when model not trained yet
        phishing_words = [
            "verify", "account", "suspended", "click here", "login",
            "password", "urgent", "winner", "free", "prize",
        ]
        hits = sum(1 for w in phishing_words if w in text.lower())
        confidence = min(0.5 + hits * 0.08, 0.99)
        prediction = "phishing" if hits >= 3 else "legitimate"
        return MLResult(
            model_used="heuristic-fallback",
            prediction=prediction,
            confidence=round(confidence, 3),
            top_features=[{"word": w, "weight": 0.1} for w in phishing_words if w in text.lower()][:10],
        )

    vectorizer = bundle["vectorizer"]
    model = bundle["model"]
    model_name = bundle.get("model_name", "unknown")
    feature_names = bundle.get("feature_names", [])

    X = vectorizer.transform([text])
    proba = model.predict_proba(X)[0]
    pred_idx = int(np.argmax(proba))
    prediction = "phishing" if pred_idx == 1 else "legitimate"
    confidence = float(proba[pred_idx])

    # Top features
    top_features: list[dict] = []
    if hasattr(model, "coef_"):
        coef = model.coef_[0] if model.coef_.ndim > 1 else model.coef_
        x_arr = X.toarray()[0]
        active = [(feature_names[i], float(coef[i] * x_arr[i]))
                  for i in range(len(feature_names)) if x_arr[i] > 0]
        active.sort(key=lambda t: abs(t[1]), reverse=True)
        top_features = [{"word": w, "weight": round(s, 4)} for w, s in active[:10]]
    elif hasattr(model, "feature_importances_"):
        x_arr = X.toarray()[0]
        active = [(feature_names[i], float(model.feature_importances_[i]))
                  for i in range(len(feature_names)) if x_arr[i] > 0]
        active.sort(key=lambda t: t[1], reverse=True)
        top_features = [{"word": w, "weight": round(s, 4)} for w, s in active[:10]]

    return MLResult(
        model_used=model_name,
        prediction=prediction,
        confidence=round(confidence, 3),
        top_features=top_features,
    )
