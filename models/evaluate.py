"""
Evaluate a saved model and print / save a full report.

Usage:
    python evaluate.py --data ../datasets/emails.csv --label label --text text
"""
from __future__ import annotations
import argparse
import json
import os
import joblib
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from sklearn.metrics import (
    classification_report, confusion_matrix, roc_curve, auc,
)
from feature_engineering import build_feature_matrix

MODEL_PATH = os.path.join(os.path.dirname(__file__), "phishing_detector.pkl")
OUT_DIR = os.path.join(os.path.dirname(__file__), "../docs/model_eval")


def evaluate(data_path: str, text_col: str, label_col: str):
    os.makedirs(OUT_DIR, exist_ok=True)

    bundle = joblib.load(MODEL_PATH)
    model = bundle["model"]
    vectorizer = bundle["vectorizer"]
    model_name = bundle.get("model_name", "unknown")

    df = pd.read_csv(data_path)[[text_col, label_col]].dropna()
    texts = df[text_col].astype(str).tolist()
    y = df[label_col].apply(lambda x: 1 if str(x).lower() in ("1", "phishing", "spam") else 0).values

    X, _, _ = build_feature_matrix(texts, vectorizer=vectorizer, fit=False)

    y_pred = model.predict(X)
    y_proba = model.predict_proba(X)[:, 1]

    print(f"\n=== {model_name} Evaluation ===")
    print(classification_report(y, y_pred, target_names=["Legitimate", "Phishing"]))

    # Confusion matrix plot
    cm = confusion_matrix(y, y_pred)
    fig, axes = plt.subplots(1, 2, figsize=(12, 5))

    axes[0].imshow(cm, cmap="Blues")
    axes[0].set_title("Confusion Matrix")
    axes[0].set_xlabel("Predicted")
    axes[0].set_ylabel("Actual")
    for i in range(2):
        for j in range(2):
            axes[0].text(j, i, cm[i, j], ha="center", va="center", fontsize=14)
    axes[0].set_xticks([0, 1])
    axes[0].set_yticks([0, 1])
    axes[0].set_xticklabels(["Legit", "Phishing"])
    axes[0].set_yticklabels(["Legit", "Phishing"])

    # ROC curve
    fpr, tpr, _ = roc_curve(y, y_proba)
    roc_auc = auc(fpr, tpr)
    axes[1].plot(fpr, tpr, label=f"AUC = {roc_auc:.3f}", color="#e94560", lw=2)
    axes[1].plot([0, 1], [0, 1], "k--", lw=1)
    axes[1].set_title("ROC Curve")
    axes[1].set_xlabel("False Positive Rate")
    axes[1].set_ylabel("True Positive Rate")
    axes[1].legend()

    plt.tight_layout()
    plot_path = os.path.join(OUT_DIR, "evaluation.png")
    plt.savefig(plot_path, dpi=150)
    print(f"Plot saved → {plot_path}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--data", required=True)
    parser.add_argument("--text", default="text")
    parser.add_argument("--label", default="label")
    args = parser.parse_args()
    evaluate(args.data, args.text, args.label)
