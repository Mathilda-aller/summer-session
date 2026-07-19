"""Clean, time-filter, language-filter, and balance collected comments."""

from __future__ import annotations

import argparse
import json
import random
import re
import unicodedata
from collections import Counter
from pathlib import Path

from langdetect import DetectorFactory, LangDetectException, detect


ROOT = Path(__file__).resolve().parents[1]
DEFAULT_INPUT = ROOT / "data" / "raw" / "youtube_comments.jsonl"
DEFAULT_OUTPUT = ROOT / "data" / "processed" / "clean_comments.jsonl"
KICKOFF_UTC = "2026-07-14T19:00:00Z"
SEED = 20260714
DetectorFactory.seed = SEED


def normalize_text(text: str) -> str:
    text = unicodedata.normalize("NFC", text)
    text = re.sub(r"https?://\S+", " ", text)
    text = re.sub(r"\s+", " ", text).strip()
    return text


def language(text: str) -> str:
    letters = re.sub(r"[^A-Za-zÀ-ÿ]", "", text)
    if len(letters) < 12:
        return "short"
    try:
        return detect(text)
    except LangDetectException:
        return "unknown"


def read_jsonl(path: Path) -> list[dict]:
    with path.open(encoding="utf-8") as handle:
        return [json.loads(line) for line in handle if line.strip()]


def write_jsonl(path: Path, rows: list[dict]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="\n") as handle:
        for row in rows:
            handle.write(json.dumps(row, ensure_ascii=False) + "\n")


def prepare(rows: list[dict], max_per_period: int) -> tuple[list[dict], dict]:
    audit = Counter(input_rows=len(rows))
    seen_ids: set[str] = set()
    seen_text: set[str] = set()
    cleaned: list[dict] = []
    language_counts: Counter = Counter()

    for row in rows:
        comment_id = str(row.get("comment_id") or "").strip()
        if not comment_id or comment_id in seen_ids:
            audit["duplicate_or_missing_id"] += 1
            continue
        seen_ids.add(comment_id)

        text = normalize_text(str(row.get("text") or ""))
        if not text:
            audit["empty_text"] += 1
            continue
        text_key = text.casefold()
        if text_key in seen_text:
            audit["duplicate_text"] += 1
            continue
        seen_text.add(text_key)

        period = row["period"]
        if period == "pre" and row["published_at"] >= KICKOFF_UTC:
            audit["pre_comments_after_kickoff"] += 1
            continue

        detected = language(text)
        language_counts[(period, detected)] += 1
        if detected != "fr":
            audit["non_french_or_too_short"] += 1
            continue

        cleaned.append(
            {
                "comment_id": comment_id,
                "period": period,
                "published_at": row["published_at"],
                "source_video": row["source_video"],
                "text": text,
                "like_count": int(row.get("like_count", 0)),
                "is_reply": bool(row.get("is_reply", False)),
                "language": detected,
                "is_demo": False,
            }
        )

    grouped = {period: [row for row in cleaned if row["period"] == period] for period in ("pre", "post")}
    target = min(max_per_period, *(len(grouped[period]) for period in grouped))
    if target == 0:
        raise ValueError("No balanced French-language sample can be created.")
    rng = random.Random(SEED)
    balanced = []
    for period in ("pre", "post"):
        balanced.extend(rng.sample(grouped[period], target))
    balanced.sort(key=lambda row: (row["period"], row["published_at"], row["comment_id"]))

    audit.update(
        french_pre=len(grouped["pre"]),
        french_post=len(grouped["post"]),
        balanced_per_period=target,
        output_rows=len(balanced),
    )
    audit_payload = {key: value for key, value in sorted(audit.items())}
    audit_payload["kickoff_utc"] = KICKOFF_UTC
    audit_payload["language_counts"] = {
        f"{period}:{lang}": count
        for (period, lang), count in sorted(language_counts.items())
    }
    return balanced, audit_payload


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", type=Path, default=DEFAULT_INPUT)
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT)
    parser.add_argument("--max-per-period", type=int, default=500)
    args = parser.parse_args()

    rows, audit = prepare(read_jsonl(args.input), args.max_per_period)
    write_jsonl(args.output, rows)
    audit_path = args.output.with_name("cleaning_audit.json")
    audit_path.write_text(json.dumps(audit, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(audit, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
