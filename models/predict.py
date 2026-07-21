"""
Predict on a single email from CLI.

Usage:
    python predict.py --text "Urgent: verify your account now"
    python predict.py --file path/to/email.txt
"""
from __future__ import annotations
import argparse
import json
import os
import sys
import joblib
import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "../backend"))
from feature_engineering import build_feature_matrix

MODEL_PATH = os.path.join(os.path.dirname(__file__), "phishing_detector.pkl")


def predict_text(text: str) -> dict:
    bundle = joblib.load(MODEL_PATH)
    model = bundle["model"]
    vectorizer = bundle["vectorizer"]
    feature_names = bundle.get("feature_names", [])

    X, _, _ = build_feature_matrix([text], vectorizer=vectorizer, fit=False)
    proba = model.predict_proba(X)[0]
    pred_idx = int(np.argmax(proba))
    prediction = "phishing" if pred_idx == 1 else "legitimate"

    top_features = []
    if hasattr(model, "coef_"):
        coef = model.coef_[0] if model.coef_.ndim > 1 else model.coef_
        x_arr = X.toarray()[0]
        active = [(feature_names[i], float(coef[i] * x_arr[i]))
                  for i in range(len(feature_names)) if x_arr[i] > 0]
        active.sort(key=lambda t: abs(t[1]), reverse=True)
        top_features = [{"word": w, "weight": round(s, 4)} for w, s in active[:10]]

    return {
        "prediction": prediction,
        "confidence": round(float(proba[pred_idx]), 4),
        "top_features": top_features,
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--text", help="Email text to classify")
    group.add_argument("--file", help="Path to .txt email file")
    args = parser.parse_args()

    text = args.text if args.text else open(args.file).read()
    result = predict_text(text)
    print(json.dumps(result, indent=2))
