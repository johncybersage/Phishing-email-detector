"""
Train multiple classifiers, compare them, and save the best model.

Usage:
    python train.py --data ../datasets/emails.csv --label label --text text

CSV must have at minimum two columns:
  - text  : raw email body
  - label : 1 = phishing, 0 = legitimate  (or "phishing"/"legitimate")
"""
from __future__ import annotations
import argparse
import os
import json
import joblib
import numpy as np
import pandas as pd
from sklearn.model_selection import train_test_split, StratifiedKFold, cross_val_score
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier
from sklearn.naive_bayes import MultinomialNB, ComplementNB
from sklearn.svm import LinearSVC
from sklearn.calibration import CalibratedClassifierCV
from sklearn.metrics import (
    accuracy_score, precision_score, recall_score, f1_score,
    roc_auc_score, confusion_matrix,
)
from feature_engineering import build_feature_matrix

MODEL_DIR = os.path.dirname(__file__)


def load_data(path: str, text_col: str, label_col: str) -> tuple[list[str], list[int]]:
    df = pd.read_csv(path)
    df = df[[text_col, label_col]].dropna()
    texts = df[text_col].astype(str).tolist()
    labels = df[label_col].apply(lambda x: 1 if str(x).lower() in ("1", "phishing", "spam") else 0).tolist()
    print(f"Loaded {len(texts)} samples | phishing={sum(labels)} | legit={len(labels)-sum(labels)}")
    return texts, labels


def evaluate(model, X_test, y_test) -> dict:
    y_pred = model.predict(X_test)
    y_proba = model.predict_proba(X_test)[:, 1] if hasattr(model, "predict_proba") else y_pred
    return {
        "accuracy": round(accuracy_score(y_test, y_pred), 4),
        "precision": round(precision_score(y_test, y_pred, zero_division=0), 4),
        "recall": round(recall_score(y_test, y_pred, zero_division=0), 4),
        "f1": round(f1_score(y_test, y_pred, zero_division=0), 4),
        "roc_auc": round(roc_auc_score(y_test, y_proba), 4),
        "confusion_matrix": confusion_matrix(y_test, y_pred).tolist(),
    }


def train(data_path: str, text_col: str = "text", label_col: str = "label"):
    texts, labels = load_data(data_path, text_col, label_col)

    X, vectorizer, feature_names = build_feature_matrix(texts, fit=True)
    y = np.array(labels)

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y
    )

    # MultinomialNB requires non-negative features — use only TF-IDF part
    tfidf_cols = len(vectorizer.get_feature_names_out())

    candidates = {
        "LogisticRegression": LogisticRegression(max_iter=1000, C=1.0, solver="lbfgs"),
        "RandomForest": RandomForestClassifier(n_estimators=200, n_jobs=-1, random_state=42),
        "ComplementNB": CalibratedClassifierCV(ComplementNB(alpha=0.1)),
        "LinearSVC": CalibratedClassifierCV(LinearSVC(max_iter=2000, C=1.0)),
    }

    results = {}
    best_name, best_f1, best_model = "", 0.0, None

    for name, clf in candidates.items():
        print(f"\nTraining {name}…")
        if name == "ComplementNB":
            clf.fit(X_train[:, :tfidf_cols], y_train)
            metrics = evaluate(clf, X_test[:, :tfidf_cols], y_test)
        else:
            clf.fit(X_train, y_train)
            metrics = evaluate(clf, X_test, y_test)

        results[name] = metrics
        print(f"  F1={metrics['f1']}  AUC={metrics['roc_auc']}")

        if metrics["f1"] > best_f1:
            best_f1 = metrics["f1"]
            best_name = name
            best_model = clf

    print(f"\n✅ Best model: {best_name} (F1={best_f1})")

    # Save
    bundle = {
        "model": best_model,
        "vectorizer": vectorizer,
        "model_name": best_name,
        "feature_names": feature_names,
        "metrics": results[best_name],
        "all_metrics": results,
    }
    out_path = os.path.join(MODEL_DIR, "phishing_detector.pkl")
    joblib.dump(bundle, out_path)
    print(f"Model saved → {out_path}")

    # Save metrics JSON for frontend
    metrics_path = os.path.join(MODEL_DIR, "metrics.json")
    with open(metrics_path, "w") as f:
        json.dump({"best_model": best_name, "results": results}, f, indent=2)
    print(f"Metrics saved → {metrics_path}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--data", required=True, help="Path to CSV dataset")
    parser.add_argument("--text", default="text", help="Text column name")
    parser.add_argument("--label", default="label", help="Label column name")
    args = parser.parse_args()
    train(args.data, args.text, args.label)
