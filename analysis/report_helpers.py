"""Small, testable transformations used by report.qmd."""

from __future__ import annotations

import pandas as pd


PERIOD_ORDER = ["pre", "post"]
SENTIMENT_ORDER = ["positive", "neutral", "negative"]


def load_comments(path: str = "data/comments.csv") -> pd.DataFrame:
    frame = pd.read_csv(path, parse_dates=["published_at"])
    frame["period"] = pd.Categorical(frame["period"], PERIOD_ORDER, ordered=True)
    frame["sentiment"] = pd.Categorical(
        frame["sentiment"], SENTIMENT_ORDER, ordered=True
    )
    return frame


def sentiment_distribution(frame: pd.DataFrame) -> pd.DataFrame:
    counts = (
        frame.groupby(["period", "sentiment"], observed=False)
        .size()
        .rename("count")
        .reset_index()
    )
    counts["share"] = counts["count"] / counts.groupby("period")["count"].transform(
        "sum"
    )
    return counts


def negative_shift_points(distribution: pd.DataFrame) -> float:
    negative = distribution.loc[distribution["sentiment"] == "negative"].set_index(
        "period"
    )["share"]
    return float((negative.loc["post"] - negative.loc["pre"]) * 100)


def topic_distribution(frame: pd.DataFrame, top_n: int = 5) -> pd.DataFrame:
    counts = (
        frame.groupby(["period", "topic"], observed=True)
        .size()
        .rename("count")
        .reset_index()
    )
    counts["share"] = counts["count"] / counts.groupby("period")["count"].transform(
        "sum"
    )
    return (
        counts.sort_values(["period", "share"], ascending=[True, False])
        .groupby("period", observed=True)
        .head(top_n)
        .reset_index(drop=True)
    )

