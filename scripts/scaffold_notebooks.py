"""Create small stage-specific notebooks for team ownership and handoff."""

from __future__ import annotations

import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
NOTEBOOKS = ROOT / "notebooks"


def markdown(source: str) -> dict:
    return {"cell_type": "markdown", "metadata": {}, "source": source.splitlines(True)}


def code(source: str) -> dict:
    return {
        "cell_type": "code",
        "execution_count": None,
        "metadata": {},
        "outputs": [],
        "source": source.splitlines(True),
    }


def notebook(title: str, purpose: str, cells: list[dict]) -> dict:
    return {
        "cells": [
            markdown(f"# {title}\n\n{purpose}\n\n**Owner:** replace with team member name before running real data.\n"),
            *cells,
        ],
        "metadata": {
            "kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"},
            "language_info": {"name": "python", "version": "3.11"},
        },
        "nbformat": 4,
        "nbformat_minor": 5,
    }


SPECS = {
    "01_collection.ipynb": notebook(
        "01 · Source selection and collection",
        "Document selected videos before running the existing YouTube scraper. Period is assigned from this manifest, not inferred from comment text.",
        [
            code("from pathlib import Path\nimport pandas as pd\n\nmanifest = pd.read_csv('../data/source_manifest.csv')\nmanifest\n"),
            markdown("## Real-data checkpoint\n\nReplace demonstration rows with actual URLs, channel names, upload timestamps, and a `selected` decision. Never store an API key in this notebook.\n"),
            code("assert set(manifest['period']) == {'pre', 'post'}\nassert manifest['source_video'].is_unique\nprint(manifest.groupby('period').size())\n"),
        ],
    ),
    "02_cleaning.ipynb": notebook(
        "02 · Cleaning and validation",
        "Apply minimal cleaning while preserving source, period, timestamp, and original text for audit.",
        [
            code("import pandas as pd\n\ncomments = pd.read_csv('../data/comments.csv')\nstart_rows = len(comments)\ncomments['text'] = comments['text'].astype(str).str.replace(r'\\s+', ' ', regex=True).str.strip()\ncomments = comments.drop_duplicates('comment_id').query(\"text != ''\").copy()\nprint({'start': start_rows, 'clean': len(comments), 'removed': start_rows - len(comments)})\n"),
            code("required = {'comment_id', 'period', 'published_at', 'source_video', 'text'}\nassert not required.difference(comments.columns)\nassert set(comments['period']) == {'pre', 'post'}\n"),
        ],
    ),
    "03_sentiment.ipynb": notebook(
        "03 · French sentiment classification",
        "Run CamemBERT on real cleaned comments. The committed demonstration file already contains synthetic labels and should not be sent through the model.",
        [
            code("import pandas as pd\n\ncomments = pd.read_csv('../data/comments.csv')\nif comments['is_demo'].astype(str).str.lower().eq('true').all():\n    raise RuntimeError('Demo corpus detected. Replace it before model inference.')\n"),
            markdown("## Model cell\n\nUncomment only after installing `transformers` and recording the exact model revision used. Review a stratified sample after inference.\n"),
            code("# from transformers import pipeline\n# classifier = pipeline('text-classification', model='ac0hik/Sentiment_Analysis_French')\n# comments['sentiment'] = [item['label'].lower() for item in classifier(comments['text'].tolist(), batch_size=32, truncation=True)]\n"),
        ],
    ),
    "04_topics.ipynb": notebook(
        "04 · Separate pre/post topic models",
        "Fit topic models independently by period, inspect representative comments, then assign human-readable labels.",
        [
            code("import pandas as pd\n\ncomments = pd.read_csv('../data/comments.csv')\npre = comments.query(\"period == 'pre'\").copy()\npost = comments.query(\"period == 'post'\").copy()\nprint({'pre': len(pre), 'post': len(post)})\n"),
            markdown("## Modelling rule\n\nStart with five LDA topics per period. Do not fit one pooled model and compare topic frequencies, because the research question asks which themes emerge or disappear. Record any change in topic count in `docs/DECISIONS.md`.\n"),
            code("# from sklearn.decomposition import LatentDirichletAllocation\n# from sklearn.feature_extraction.text import TfidfVectorizer\n# Fit one vectorizer and one model for each period, then inspect top terms and representative comments.\n"),
        ],
    ),
    "05_visualization.ipynb": notebook(
        "05 · Analysis checks and visualization",
        "Reproduce the report's core summary values before integrating them into Quarto.",
        [
            code("import sys\nsys.path.insert(0, '..')\nfrom analysis.report_helpers import load_comments, sentiment_distribution, negative_shift_points, topic_distribution\n\ncomments = load_comments('../data/comments.csv')\ndistribution = sentiment_distribution(comments)\nprint(distribution)\nprint(f\"Negative shift: {negative_shift_points(distribution):.1f} percentage points\")\n"),
            code("topic_distribution(comments)\n"),
        ],
    ),
}


def main() -> None:
    NOTEBOOKS.mkdir(exist_ok=True)
    for filename, content in SPECS.items():
        path = NOTEBOOKS / filename
        path.write_text(json.dumps(content, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
        print(f"Wrote {path.relative_to(ROOT)}")


if __name__ == "__main__":
    main()

