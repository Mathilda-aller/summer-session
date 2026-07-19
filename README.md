# Pre-Match vs Post-Match

This project examines how French-language YouTube conversation changed around France's 0–2 semifinal defeat to Spain at the 2026 FIFA World Cup. It is a narrative-first data journalism report: the main objective is to make the research question, evidence trail, findings, and limitations easy to follow rather than to maximize model complexity.

## Final deliverables

- [Final report (PDF)](report.pdf)
- [Quarto source used to generate the report](report.qmd)
- [Published HTML report](https://mathilda-aller.github.io/summer-session/report.html)

## Problem and objectives

The central question is whether confidence expressed before the match matches the emotional reaction after elimination. The project aims to:

1. collect a documented sample of French-language YouTube comments from two pre-match and two post-match videos;
2. prevent post-match comments on preview videos from contaminating the “before” group;
3. compare sentiment proportions in balanced samples;
4. model discussion topics separately before and after the match; and
5. present the comparison as a clear, reproducible English-language report.

## Progress and current results

The official YouTube Data API collection retrieved 1,397 comments and replies from four selected videos. Cleaning removed duplicates, non-French or very short comments, and 44 preview-source comments posted after kick-off. The final analytical sample contains 902 observed comments, balanced at 451 before and 451 after.

The current checked-in sentiment labels use the transparent French lexicon baseline recorded in `sentiment_method`. The optional CamemBERT script replaces those labels with genuine transformer predictions when run in an environment that has PyTorch and Transformers. The report always reads the method stored in the data; it never silently treats one method as another. Five-topic LDA models are fitted separately for the two periods.

## Lessons and bottlenecks

- A source labelled “pre-match” still receives comments after the game. The kick-off timestamp must therefore be part of the cleaning rule.
- API credentials and raw responses should remain local, while source metadata, processed data, and audits should be versioned.
- Balanced period counts make charts comparable but do not make YouTube users representative of Francophone opinion.
- Large language models are not necessary for a reproducible report, but any model substitution must be disclosed in the processed data and narrative.
- Quarto's bundled Typst engine produces the required PDF without a separate LaTeX installation.

## Team and contributions

The course rubric requires names, student IDs, and contributions. Replace the three outstanding rows and confirm Mathilda's student ID before submission.

| Member | Student ID | Main contribution |
|---|---|---|
| Mathilda | **Required** | Repository ownership and project coordination; contribution details to confirm |
| **Member name required** | **Required** | YouTube source selection and collection |
| **Member name required** | **Required** | Sentiment analysis and validation |
| **Member name required** | **Required** | Topic modelling, visualization, and report review |

## Reproduce the analysis

Create a local `.env` from `.env.example` and add `YOUTUBE_API_KEY`. The `.env` file and raw API exports are ignored by Git.

```powershell
# 1. Collect the four manifest sources
python scripts/collect_youtube_comments.py --include-replies

# 2. Clean, time-filter, language-filter, and balance
python scripts/prepare_comments.py

# 3. Fit the transparent sentiment baseline and separate LDA topics
python scripts/analyze_comments.py
python scripts/validate_data.py

# 4. Render the web report and required PDF
$env:QUARTO_PYTHON = "D:\Anaconda3\python.exe"
quarto render report.qmd --to html
quarto render report.qmd --to typst
```

Optional genuine CamemBERT inference:

```powershell
python scripts/analyze_with_camembert.py
python scripts/validate_data.py
quarto render report.qmd --to html
quarto render report.qmd --to typst
```

## Repository map

```text
data/source_manifest.csv       selected public videos and comparison periods
data/processed/                cleaned corpus and audit summaries
notebooks/                     stage-specific workflow notebooks
scripts/                       collection, cleaning, analysis, and validation
analysis/                      small transformations used by the report
assets/                        HTML report styles and interaction
docs/                          methodology, decisions, and collaboration notes
report.qmd                     single source for HTML and PDF reports
report.pdf                     final PDF generated from report.qmd via Typst
```

See [docs/METHODOLOGY.md](docs/METHODOLOGY.md) for the data contract and interpretation rules, and [docs/DECISIONS.md](docs/DECISIONS.md) for the project log.
