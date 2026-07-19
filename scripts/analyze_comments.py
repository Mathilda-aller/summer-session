"""Create a lightweight, fully local analysis of the cleaned comment corpus.

Sentiment is a transparent French lexicon baseline. Topics are fitted separately
for the pre- and post-match subsets with scikit-learn LDA. This script does not
claim to reproduce a transformer classifier; it creates an auditable interim
dataset that the report can render without PyTorch.
"""

from __future__ import annotations

import argparse
import json
import re
import unicodedata
from collections import Counter
from pathlib import Path

import pandas as pd
from sklearn.decomposition import LatentDirichletAllocation
from sklearn.feature_extraction.text import CountVectorizer


POSITIVE = {
    "admirable", "allez", "beau", "bien", "bonne", "bon", "bravo",
    "champion", "confiance", "excellent", "exceptionnel", "fier", "fiers",
    "fort", "forte", "gagne", "gagner", "genial", "incroyable", "magnifique",
    "meilleur", "merci", "plaisir", "respect", "super", "talent", "victoire",
}
NEGATIVE = {
    "arrogance", "catastrophe", "defaite", "deception", "decue", "decu",
    "degout", "elimine", "elimination", "erreur", "excuse", "faible", "faute",
    "honte", "incapable", "lamentable", "mauvais", "mercenaire", "nul", "nulle",
    "perd", "perdre", "perdu", "pitoyable", "probleme", "rage", "rate", "ridicule",
    "triste",
}
NEGATIONS = {"ne", "non", "pas", "plus", "jamais", "aucun", "sans"}
STOPWORDS = {
    "ai", "aie", "ainsi", "alors", "apres", "as", "assez", "au", "aucun",
    "aux", "avec", "avoir", "ca", "car", "ce", "cela", "celle", "ces", "cet",
    "cette", "comme", "dans", "de", "depuis", "des", "donc", "dont", "du",
    "elle", "elles", "en", "encore", "entre", "est", "et", "ete", "etait", "etre",
    "fait", "faire", "font", "il", "ils", "je", "juste", "la", "le", "les", "leur",
    "leurs", "lui", "ma", "mais", "me", "meme", "mes", "moi", "moins", "mon",
    "ne", "nos", "notre", "nous", "on", "ont", "ou", "par", "pas", "peut", "plus",
    "pour", "qu", "quand", "que", "quel", "quelle", "qui", "quoi", "sa", "sans",
    "se", "sera", "ses", "si", "son", "sont", "sur", "ta", "te", "tes", "toi", "ton",
    "tous", "tout", "tres", "tu", "un", "une", "va", "vont", "vos", "votre", "vous",
    # Match and team identifiers occur in nearly every document and hide themes.
    "aurait", "bleu", "bleus", "cest", "equipe", "espagne", "france", "francais",
    "foot", "match",
}
TOPIC_NAMES = {
    "pre": [
        "Opposition and defensive match-ups",
        "Confidence and win predictions",
        "World Cup trajectory",
        "Selection and tactical choices",
        "Expected level of performance",
    ],
    "post": [
        "Tournament outcome and final",
        "Players, Deschamps and refereeing",
        "Performance appraisal",
        "Midfield and tactical control",
        "Counterfactuals and missed chances",
    ],
}


def ascii_tokens(text: str) -> list[str]:
    folded = unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode()
    return re.findall(r"[a-z]{2,}", folded.lower())


def baseline_sentiment(text: str) -> tuple[str, int]:
    tokens = ascii_tokens(text)
    score = 0
    for index, token in enumerate(tokens):
        value = int(token in POSITIVE) - int(token in NEGATIVE)
        window = tokens[max(0, index - 3):index]
        if value and any(word in NEGATIONS for word in window):
            value *= -1
        score += value
    score += 2 * sum(text.count(mark) for mark in ("😍", "❤", "👏", "🔥"))
    score -= 2 * sum(text.count(mark) for mark in ("😡", "🤡", "💩", "👎"))
    label = "positive" if score > 0 else "negative" if score < 0 else "neutral"
    return label, score


def fit_topics(frame: pd.DataFrame, count: int) -> tuple[pd.Series, dict[str, object]]:
    assignments = pd.Series(index=frame.index, dtype="object")
    audit: dict[str, object] = {}
    for period in ("pre", "post"):
        subset = frame.loc[frame["period"] == period]
        vectorizer = CountVectorizer(
            tokenizer=ascii_tokens,
            token_pattern=None,
            stop_words=sorted(STOPWORDS),
            min_df=4,
            max_df=0.90,
            max_features=2500,
            ngram_range=(1, 2),
        )
        matrix = vectorizer.fit_transform(subset["text"])
        model = LatentDirichletAllocation(
            n_components=count,
            random_state=42,
            learning_method="batch",
            max_iter=30,
        )
        weights = model.fit_transform(matrix)
        terms = vectorizer.get_feature_names_out()
        labels: list[str] = []
        topic_rows: list[dict[str, object]] = []
        for number, component in enumerate(model.components_, start=1):
            top = [terms[index] for index in component.argsort()[-8:][::-1]]
            label = TOPIC_NAMES[period][number - 1]
            labels.append(label)
            topic_rows.append({"topic": number, "label": label, "top_terms": top})
        chosen = weights.argmax(axis=1)
        assignments.loc[subset.index] = [labels[index] for index in chosen]
        audit[period] = {
            "documents": int(len(subset)),
            "vocabulary_size": int(matrix.shape[1]),
            "topics": topic_rows,
        }
    return assignments, audit


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", type=Path, default=Path("data/processed/clean_comments.jsonl"))
    parser.add_argument("--output", type=Path, default=Path("data/comments.csv"))
    parser.add_argument("--audit", type=Path, default=Path("data/processed/analysis_audit.json"))
    parser.add_argument("--topics", type=int, default=5)
    args = parser.parse_args()

    rows = [json.loads(line) for line in args.input.read_text(encoding="utf-8").splitlines()]
    frame = pd.DataFrame(rows)
    scored = frame["text"].map(baseline_sentiment)
    frame["sentiment"] = scored.map(lambda result: result[0])
    frame["sentiment_score"] = scored.map(lambda result: result[1])
    frame["sentiment_method"] = "french_lexicon_baseline_v1"
    frame["topic"], topic_audit = fit_topics(frame, args.topics)

    columns = [
        "comment_id", "period", "published_at", "source_video", "text",
        "sentiment", "sentiment_score", "sentiment_method", "topic", "is_demo",
        "like_count", "is_reply", "language",
    ]
    args.output.parent.mkdir(parents=True, exist_ok=True)
    frame[columns].to_csv(args.output, index=False, encoding="utf-8")

    audit = {
        "records": int(len(frame)),
        "sentiment_method": "french_lexicon_baseline_v1",
        "sentiment_counts": {
            period: dict(Counter(frame.loc[frame["period"] == period, "sentiment"]))
            for period in ("pre", "post")
        },
        "topic_model": "scikit-learn LatentDirichletAllocation",
        "topic_count_per_period": args.topics,
        "topic_details": topic_audit,
    }
    args.audit.write_text(json.dumps(audit, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(audit["sentiment_counts"], ensure_ascii=False))
    print(f"Wrote {len(frame)} observed comments to {args.output}")


if __name__ == "__main__":
    main()
