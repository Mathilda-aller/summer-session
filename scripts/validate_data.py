"""Validate the report's input contract before rendering."""

from __future__ import annotations

import argparse
import csv
from collections import Counter
from pathlib import Path


REQUIRED_COLUMNS = {
    "comment_id",
    "period",
    "published_at",
    "source_video",
    "text",
    "sentiment",
    "topic",
    "is_demo",
}
VALID_PERIODS = {"pre", "post"}
VALID_SENTIMENTS = {"positive", "neutral", "negative"}


def validate(path: Path) -> None:
    with path.open(encoding="utf-8-sig", newline="") as handle:
        rows = list(csv.DictReader(handle))

    if not rows:
        raise ValueError("The comment dataset is empty.")
    missing = REQUIRED_COLUMNS.difference(rows[0])
    if missing:
        raise ValueError(f"Missing required columns: {sorted(missing)}")

    ids = [row["comment_id"] for row in rows]
    if len(ids) != len(set(ids)):
        raise ValueError("comment_id must be unique.")
    if {row["period"] for row in rows} != VALID_PERIODS:
        raise ValueError("period must contain both 'pre' and 'post' values.")
    invalid_sentiments = {row["sentiment"] for row in rows} - VALID_SENTIMENTS
    if invalid_sentiments:
        raise ValueError(f"Invalid sentiments: {sorted(invalid_sentiments)}")
    if any(not row["text"].strip() for row in rows):
        raise ValueError("Every record must contain text.")

    counts = Counter(row["period"] for row in rows)
    imbalance = max(counts.values()) / min(counts.values())
    if imbalance > 1.25:
        raise ValueError(f"Period imbalance is too high: {dict(counts)}")
    print(f"Validated {len(rows)} records: {dict(counts)}")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("path", nargs="?", default="data/comments.csv", type=Path)
    args = parser.parse_args()
    validate(args.path)


if __name__ == "__main__":
    main()

