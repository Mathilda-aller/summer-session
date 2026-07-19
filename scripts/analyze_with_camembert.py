"""Replace baseline sentiment labels with real CamemBERT inference results.

Install PyTorch and Transformers in the environment where this script is run.
The script deliberately fails instead of fabricating outputs if dependencies or
model files are unavailable.
"""

from __future__ import annotations

import argparse
from pathlib import Path

import pandas as pd


MODEL_NAME = "ac0hik/Sentiment_Analysis_French"


def normalize_label(label: str) -> str:
    lowered = label.lower()
    for expected in ("positive", "neutral", "negative"):
        if expected in lowered:
            return expected
    raise ValueError(f"Unexpected model label: {label!r}")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", type=Path, default=Path("data/comments.csv"))
    parser.add_argument("--output", type=Path, default=Path("data/comments.csv"))
    parser.add_argument("--batch-size", type=int, default=16)
    args = parser.parse_args()

    try:
        from transformers import pipeline
    except ImportError as error:
        raise SystemExit(
            "This optional step requires PyTorch and Transformers. "
            "No model result has been written."
        ) from error

    frame = pd.read_csv(args.input)
    classifier = pipeline("text-classification", model=MODEL_NAME, device=-1)
    predictions = classifier(
        frame["text"].astype(str).tolist(),
        batch_size=args.batch_size,
        truncation=True,
        max_length=512,
    )
    frame["sentiment"] = [normalize_label(item["label"]) for item in predictions]
    frame["sentiment_score"] = [float(item["score"]) for item in predictions]
    frame["sentiment_method"] = MODEL_NAME
    frame.to_csv(args.output, index=False, encoding="utf-8")
    print(f"Wrote {len(frame)} real {MODEL_NAME} predictions to {args.output}")


if __name__ == "__main__":
    main()
