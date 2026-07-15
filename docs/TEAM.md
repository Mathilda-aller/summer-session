# Team responsibilities

Replace role labels with names once the group confirms ownership. Commit the name changes from each member's own Git identity where possible.

| Role | Primary responsibility | Evidence in the repository |
|---|---|---|
| A · Data collection | Select sources, collect comments, maintain the manifest | `notebooks/01_collection.ipynb`, `data/source_manifest.csv` |
| B · Sentiment | Run and review CamemBERT classification, quantify the shift | `notebooks/03_sentiment.ipynb`, sentiment section in `report.qmd` |
| C · Topics and visuals | Fit separate topic models, create visual comparisons | `notebooks/04_topics.ipynb`, topic and lexical sections in `report.qmd` |
| D · Report integration | Write the narrative, integrate Quarto, check rendering | `report.qmd`, `assets/`, documentation |

## Collaboration checklist

- Pull before starting a working session.
- Make one focused change per commit.
- Use a descriptive commit message that names the output, not the activity.
- Add decisions that affect interpretation to `docs/DECISIONS.md`.
- Do not commit API keys, tokens, or unreviewed personal data.
- Before submission, verify that the Git author history reflects actual individual work.

