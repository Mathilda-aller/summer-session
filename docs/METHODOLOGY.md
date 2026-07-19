# Methodology and real-data handoff

## Research design

The project compares French-language YouTube comments published around the France–Spain World Cup semifinal on 14 July 2026. The comparison is source-based: videos are assigned to a `pre` or `post` bucket before their comments are collected. This avoids misclassifying a late comment on a preview video as post-match reaction.

The collection retrieved 1,397 comments and replies from four selected videos, two per period. After cleaning and balancing, the analytical corpus contains 902 comments, 451 per period. Selection decisions are recorded in `data/source_manifest.csv`.

## Data contract

`report.qmd` expects `data/comments.csv` with these columns:

| Column | Meaning | Rule |
|---|---|---|
| `comment_id` | Stable comment identifier | Unique and non-empty |
| `period` | Comparison group | Exactly `pre` or `post` |
| `published_at` | Comment timestamp | ISO 8601 preferred |
| `source_video` | Key into the source manifest | Non-empty |
| `text` | Original or cleaned French text | Non-empty |
| `sentiment` | Model output | `positive`, `neutral`, or `negative` |
| `topic` | Human-readable topic label | Assigned after topic review |
| `is_demo` | Disclosure flag | `false` for collected comments |

Run `python scripts/validate_data.py` before every render. The validation deliberately rejects missing periods, duplicate IDs, invalid labels, empty text, and a period imbalance above 1.25:1.

## Collection protocol

1. Record candidate video URL, channel, upload time, content type, and intended period in the source manifest.
2. Confirm that the video is primarily about the selected match and that discussion is mainly in French.
3. Collect comments through the YouTube Data API or the previously validated project scraper.
4. Preserve raw exports outside the processed file. Do not overwrite the only copy of collected text.
5. Add `period` from the manifest, not from sentiment or comment content.

API keys must be supplied through environment variables and never committed.

## Cleaning protocol

- Normalize whitespace and remove exact duplicate comment IDs.
- Keep the original text for audit, even if a separate normalized field is introduced.
- Preserve `period`, `published_at`, and `source_video` through every transformation.
- Report how many rows are removed at each stage.
- Do not remove emoji before confirming whether the sentiment model uses them.

## Sentiment analysis

The checked-in analysis uses `french_lexicon_baseline_v1`, a transparent rule baseline implemented in `scripts/analyze_comments.py`. It counts curated French polarity terms, handles nearby negation, and includes a small set of unambiguous emoji. This is auditable but limited in its treatment of irony and context.

The optional `scripts/analyze_with_camembert.py` runs `ac0hik/Sentiment_Analysis_French` and replaces the baseline labels only after genuine inference succeeds. It also replaces `sentiment_method` with the model identifier. The report reads that field dynamically, so an unrun model is never represented as completed.

Before interpreting aggregate results, manually review a stratified sample from all six period-sentiment combinations. Pay particular attention to sarcasm, football idioms, single-token comments, and comments that quote someone else.

## Topic modelling

Train topic models separately on `pre` and `post` subsets. Start with five topics per period to match the project brief. Inspect top terms and representative comments before assigning human-readable labels. If five topics are incoherent, change the count and record the reason in `docs/DECISIONS.md`.

## Interpretation rules

- Describe the corpus as “comments in the selected YouTube sample,” not “Francophone public opinion.”
- Report percentage-point changes alongside counts.
- Treat word clouds as exploratory aids, not evidence by themselves.
- Separate verified match facts from model-derived claims.
- Keep the demonstration disclosure visible until every record has `is_demo = false`.

## Rendering

1. Run `python scripts/validate_data.py`.
2. Set `QUARTO_PYTHON` to the analysis environment if Quarto cannot discover it.
3. Render HTML with `quarto render report.qmd --to html`.
4. Render the required PDF with `quarto render report.qmd --to typst`. Quarto 1.9 bundles Typst, so this does not require TinyTeX.
5. Render PDF pages to images and visually inspect the complete document before submission.
