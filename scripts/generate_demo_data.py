"""Create a deterministic, clearly labelled demonstration corpus.

The generated records exercise the report end to end while real YouTube
collection is pending. They are synthetic and must never be described as
observed comments.
"""

from __future__ import annotations

import csv
import random
from collections import Counter
from datetime import datetime, timedelta, timezone
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT / "data"
SEED = 20260714
N_PER_PERIOD = 360

SENTIMENT_COUNTS = {
    "pre": {"positive": 205, "neutral": 101, "negative": 54},
    "post": {"positive": 50, "neutral": 86, "negative": 224},
}

TOPIC_COUNTS = {
    "pre": {
        "Predictions": 122,
        "Line-up": 86,
        "Confidence": 79,
        "Tactics": 44,
        "Respect for Spain": 29,
    },
    "post": {
        "Player criticism": 101,
        "Tactical blame": 90,
        "Spain's defence": 79,
        "Disappointment": 61,
        "What comes next": 29,
    },
}

TEXT_TEMPLATES = {
    "Predictions": [
        "Je vois un match serré mais les Bleus vont passer.",
        "Mon prono: victoire de la France avec un but d'écart.",
        "Ça va se jouer sur un détail, confiance aux Bleus.",
    ],
    "Line-up": [
        "Cette composition peut faire très mal devant.",
        "Olise et Dembélé doivent trouver Mbappé rapidement.",
        "Le onze est ambitieux, il faudra gagner le milieu.",
    ],
    "Confidence": [
        "On y croit, cette équipe a montré beaucoup de caractère.",
        "Les Bleus ont les armes pour aller en finale.",
        "Une génération pareille doit saisir sa chance.",
    ],
    "Tactics": [
        "Le pressing et les transitions seront la clé du match.",
        "Il ne faut surtout pas laisser l'Espagne installer son jeu.",
        "Le duel au milieu décidera de la rencontre.",
    ],
    "Respect for Spain": [
        "Attention, l'Espagne défend très bien depuis le début.",
        "La Roja est solide, ce sera loin d'être facile.",
        "Respect à cette équipe espagnole, elle concède très peu.",
    ],
    "Player criticism": [
        "Trop de joueurs sont passés à côté de leur demi-finale.",
        "On attendait beaucoup plus des cadres dans un tel match.",
        "Les choix et les gestes techniques ont manqué de justesse.",
    ],
    "Tactical blame": [
        "Le plan de jeu n'a jamais permis de créer du danger.",
        "Aucune solution face au bloc espagnol, c'était trop prévisible.",
        "Le milieu a été étouffé et les changements sont arrivés tard.",
    ],
    "Spain's defence": [
        "L'Espagne a fermé tous les espaces, victoire méritée.",
        "Quelle maîtrise défensive de la Roja pendant tout le match.",
        "Impossible de contourner ce bloc espagnol si bien organisé.",
    ],
    "Disappointment": [
        "Quelle déception après tout l'espoir autour de cette équipe.",
        "Sortir sans vraiment inquiéter l'adversaire fait très mal.",
        "Une demi-finale frustrante, le score raconte bien le match.",
    ],
    "What comes next": [
        "Il faudra tirer les leçons et reconstruire pour la suite.",
        "Merci pour le parcours, maintenant place au prochain cycle.",
        "Cette génération peut revenir plus forte après cet échec.",
    ],
}


def expanded_labels(counts: dict[str, int]) -> list[str]:
    return [label for label, count in counts.items() for _ in range(count)]


def build_records(period: str, rng: random.Random) -> list[dict[str, str]]:
    sentiments = expanded_labels(SENTIMENT_COUNTS[period])
    topics = expanded_labels(TOPIC_COUNTS[period])
    rng.shuffle(sentiments)
    rng.shuffle(topics)

    if period == "pre":
        start = datetime(2026, 7, 13, 8, tzinfo=timezone.utc)
        span_minutes = 34 * 60
        videos = ["pre_preview_01", "pre_lineup_02", "pre_prediction_03"]
    else:
        start = datetime(2026, 7, 14, 21, tzinfo=timezone.utc)
        span_minutes = 27 * 60
        videos = ["post_highlights_01", "post_reaction_02", "post_analysis_03"]

    records = []
    for index, (sentiment, topic) in enumerate(zip(sentiments, topics), start=1):
        minute_offset = round((index - 1) * span_minutes / (N_PER_PERIOD - 1))
        text = rng.choice(TEXT_TEMPLATES[topic])
        records.append(
            {
                "comment_id": f"demo_{period}_{index:04d}",
                "period": period,
                "published_at": (start + timedelta(minutes=minute_offset)).isoformat(),
                "source_video": videos[(index - 1) % len(videos)],
                "text": text,
                "sentiment": sentiment,
                "topic": topic,
                "is_demo": "true",
            }
        )
    return records


def write_comments(records: list[dict[str, str]]) -> None:
    path = DATA_DIR / "comments.csv"
    with path.open("w", encoding="utf-8-sig", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(records[0]))
        writer.writeheader()
        writer.writerows(records)


def write_manifest() -> None:
    rows = [
        ("pre_preview_01", "pre", "Match preview", "demonstration"),
        ("pre_lineup_02", "pre", "Line-up discussion", "demonstration"),
        ("pre_prediction_03", "pre", "Predictions", "demonstration"),
        ("post_highlights_01", "post", "Match highlights", "demonstration"),
        ("post_reaction_02", "post", "Immediate reaction", "demonstration"),
        ("post_analysis_03", "post", "Tactical analysis", "demonstration"),
    ]
    path = DATA_DIR / "demo_source_manifest.csv"
    with path.open("w", encoding="utf-8-sig", newline="") as handle:
        writer = csv.writer(handle)
        writer.writerow(["source_video", "period", "content_type", "status"])
        writer.writerows(rows)


def main() -> None:
    DATA_DIR.mkdir(exist_ok=True)
    rng = random.Random(SEED)
    records = build_records("pre", rng) + build_records("post", rng)
    write_comments(records)
    write_manifest()

    periods = Counter(row["period"] for row in records)
    print(f"Wrote {len(records)} demonstration records: {dict(periods)}")


if __name__ == "__main__":
    main()
