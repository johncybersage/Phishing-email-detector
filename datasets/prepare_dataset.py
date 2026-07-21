"""
Dataset preparation script.

Downloads / processes public phishing datasets into a unified CSV:
  text, label (1=phishing, 0=legitimate)

Supported sources:
  1. SpamAssassin public corpus (ham + spam)
  2. Enron email dataset (CSV from Kaggle)
  3. Nazario phishing corpus (mbox files)
  4. Generic CSV with configurable columns

Usage:
    python prepare_dataset.py --source spamassassin --out emails.csv
    python prepare_dataset.py --source csv --input raw.csv --text body --label label --out emails.csv
"""
from __future__ import annotations
import argparse
import os
import re
import email
import mailbox
import pandas as pd
from pathlib import Path


def _clean(text: str) -> str:
    text = re.sub(r"\s+", " ", text)
    return text.strip()[:10_000]


def from_spamassassin(base_dir: str) -> pd.DataFrame:
    """
    Expects SpamAssassin directory layout:
      base_dir/ham/  and  base_dir/spam/
    """
    records = []
    for label, folder in [(0, "ham"), (1, "spam")]:
        path = Path(base_dir) / folder
        if not path.exists():
            print(f"  Skipping {path} (not found)")
            continue
        for fp in path.iterdir():
            try:
                raw = fp.read_bytes().decode("utf-8", errors="replace")
                msg = email.message_from_string(raw)
                body = ""
                if msg.is_multipart():
                    for part in msg.walk():
                        if part.get_content_type() == "text/plain":
                            body = part.get_payload(decode=True).decode("utf-8", errors="replace")
                            break
                else:
                    body = msg.get_payload(decode=True).decode("utf-8", errors="replace")
                records.append({"text": _clean(body), "label": label})
            except Exception:
                pass
    return pd.DataFrame(records)


def from_mbox(mbox_path: str, label: int) -> pd.DataFrame:
    """Parse a .mbox file (e.g. Nazario phishing corpus)."""
    records = []
    try:
        mbox = mailbox.mbox(mbox_path)
        for msg in mbox:
            body = ""
            if msg.is_multipart():
                for part in msg.walk():
                    if part.get_content_type() == "text/plain":
                        try:
                            body = part.get_payload(decode=True).decode("utf-8", errors="replace")
                        except Exception:
                            pass
                        break
            else:
                try:
                    body = msg.get_payload(decode=True).decode("utf-8", errors="replace")
                except Exception:
                    body = str(msg.get_payload())
            if body:
                records.append({"text": _clean(body), "label": label})
    except Exception as e:
        print(f"  Error reading mbox: {e}")
    return pd.DataFrame(records)


def from_csv(path: str, text_col: str, label_col: str) -> pd.DataFrame:
    df = pd.read_csv(path)[[text_col, label_col]].dropna()
    df = df.rename(columns={text_col: "text", label_col: "label"})
    df["label"] = df["label"].apply(
        lambda x: 1 if str(x).lower() in ("1", "phishing", "spam") else 0
    )
    df["text"] = df["text"].astype(str).apply(_clean)
    return df


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--source", choices=["spamassassin", "mbox", "csv"], required=True)
    parser.add_argument("--input", help="Input path (dir for spamassassin, file for mbox/csv)")
    parser.add_argument("--text", default="text", help="Text column (csv mode)")
    parser.add_argument("--label", default="label", help="Label column (csv mode)")
    parser.add_argument("--mbox-label", type=int, default=1, help="Label for mbox (1=phishing)")
    parser.add_argument("--out", default="emails.csv")
    args = parser.parse_args()

    if args.source == "spamassassin":
        df = from_spamassassin(args.input or ".")
    elif args.source == "mbox":
        df = from_mbox(args.input, args.mbox_label)
    else:
        df = from_csv(args.input, args.text, args.label)

    df = df[df["text"].str.len() > 20].drop_duplicates(subset="text")
    df.to_csv(args.out, index=False)
    print(f"Saved {len(df)} samples → {args.out}")
    print(df["label"].value_counts())


if __name__ == "__main__":
    main()
