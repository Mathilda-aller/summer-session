# Methodology and real-data handoff

## Research design

The project compares French-language YouTube comments published around the France–Spain World Cup semifinal on 14 July 2026. The comparison is source-based: videos are assigned to a `pre` or `post` bucket before their comments are collected. This avoids misclassifying a late comment on a preview video as post-match reaction.

The intended corpus contains 1,000 to 1,500 comments, split as evenly as practical across the two periods. Two to three videos should be selected in each period from established French-language sports or news channels. Selection decisions must be recorded in `data/source_manifest.csv` before collection.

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

The planned classifier is `ac0hik/Sentiment_Analysis_French`, a CamemBERT model producing positive, neutral, and negative labels. Inference should be batched, versioned, and run on the cleaned French text. Record the model name and revision in the notebook output.

Before interpreting aggregate results, manually review a stratified sample from all six period-sentiment combinations. Pay particular attention to sarcasm, football idioms, single-token comments, and comments that quote someone else.

## Topic modelling

Train topic models separately on `pre` and `post` subsets. Start with five topics per period to match the project brief. Inspect top terms and representative comments before assigning human-readable labels. If five topics are incoherent, change the count and record the reason in `docs/DECISIONS.md`.

## Interpretation rules

- Describe the corpus as “comments in the selected YouTube sample,” not “Francophone public opinion.”
- Report percentage-point changes alongside counts.
- Treat word clouds as exploratory aids, not evidence by themselves.
- Separate verified match facts from model-derived claims.
- Keep the demonstration disclosure visible until every record has `is_demo = false`.

## Replacing the demonstration corpus

1. Back up `data/comments.csv` if the demo snapshot is still useful.
2. Export the processed real corpus to the same path and schema.
3. Set `is_demo` to `false` on every observed record.
4. Run `python scripts/validate_data.py`.
5. Render with `quarto render report.qmd`.
6. Read every paragraph around a number and update any interpretation that was written for the demonstration output.

