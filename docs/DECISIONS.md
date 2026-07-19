# Decision and meeting log

This file is intentionally lightweight. Add one entry after each working session so that decisions are visible in the repository history.

## 15 July 2026 · Project setup

**Present:** report integration role; initial repository setup.

**Decisions**

- Use the France–Spain semifinal as the case study after verifying the 2–0 result against current reporting and the official FIFA schedule.
- Prioritize a strong, narrative HTML report because presentation quality is the main project objective.
- Build a deterministic demonstration corpus first so the complete report can be rendered before API collection is available.
- Label demonstration data prominently and avoid presenting synthetic percentages as research findings.
- Use one processed-data contract so the final corpus can replace the demo without redesigning the report.
- Write the final report in English while keeping analyzed comments in French.

**Open items**

- Add the four team member names to the report metadata.
- Select and record the real pre-match and post-match videos.
- Collect comments, run the classifier, review topic coherence, and replace the demonstration corpus.
- Assign each real contribution to the correct team member before final submission.

## 19 July 2026 · Real collection and final-report pipeline

**Present:** report integration role.

**Decisions**

- Use the four videos recorded in `data/source_manifest.csv`: two previews and two post-match reactions.
- Keep `.env` and raw API responses out of version control; commit only the selected-source manifest, cleaned analytical data, and audits.
- Remove preview-source comments posted at or after the 19:00 UTC kick-off to prevent period leakage.
- Balance the cleaned French corpus at 451 comments per period.
- Fit LDA separately by period and name topics after reviewing their top terms.
- Keep the checked-in sentiment result as a disclosed French lexicon baseline. Provide CamemBERT as an optional real inference step rather than claiming an unrun model.
- Generate the required PDF from the same Quarto source with the Typst engine bundled in Quarto 1.9.

**Evidence produced**

- `data/processed/cleaning_audit.json`
- `data/processed/analysis_audit.json`
- `data/comments.csv`
- `report.pdf`

**Open item**

- Add all member names, student IDs, and confirmed contribution descriptions before submission.

## Entry template

### YYYY-MM-DD · Short session title

**Present:** names or role labels.

**Decisions**

- Decision and short reason.

**Evidence produced**

- File, notebook, chart, or validation output.

**Next owner and action**

- Person or role: concrete action.
