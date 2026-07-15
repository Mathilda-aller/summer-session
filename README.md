# Pre-Match vs Post-Match

A narrative-first Quarto report about shifts in Francophone football conversation around the France–Spain 2026 World Cup semifinal.

The repository is intentionally ready to render with a deterministic demonstration dataset. Demonstration results are labelled throughout the report and must not be presented as observed public opinion. Replace `data/comments.csv` with the real, processed YouTube-comment export when collection is complete.

## Quick start

```powershell
python scripts/generate_demo_data.py
quarto render report.qmd
```

The rendered report is written to `_site/index.html`.

## Project map

```text
data/                 generated demonstration data and source manifest
notebooks/            stage-specific pipeline notebooks
scripts/              deterministic data generation and checks
assets/               report styles and interaction
docs/                 collaboration and methodology notes
report.qmd            final narrative report
```

See `docs/METHODOLOGY.md` for the real-data replacement contract and `docs/DECISIONS.md` for the project log.

