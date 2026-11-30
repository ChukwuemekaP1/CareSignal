# CareSignal — Team Tasks

## Done (submission stage)

- [x] Repository structure: `app.py`, `src/`, `pages/`, `data/raw/`, `data/processed/`, `outputs/analysis/`, `tests/`, `docs/`
- [x] `requirements.txt`, `.gitignore`, `README.md` (full install + run instructions)
- [x] All docs: brief, dictionary, quality report, findings, problem definition, methodology, executive summary
- [x] Data layer: `data_loader` (parquet + CSV fallback), `validate`, `panel` with correct grain
- [x] Analytical engine: `radar`, `capacity`, `elective`, `workforce`, `efficiency`, `equity`, `thresholds`
- [x] Six-section Streamlit product with filters, drill-down, recommendations and evidence section
- [x] 22 pytest cases green; all pages smoke-tested headless; filters and drill-down interaction-tested
- [x] Missing-data setup message verified; synthetic labels on every page; thresholds visible
- [x] Ranking output cross-checked against source data (10/10 totals exact)

## Optional follow-ups (post-submission)

- [ ] Threshold scenario controls on the radar page (strict/loose sensitivity trio)
- [ ] Demo walkthrough script for the judges
- [ ] Remove redundant `.gitkeep` files now that folders hold real files
- [ ] Consider trimming unused `jupyter`/`matplotlib`/`scipy` requirements (verified harmless, only slow installs)

## Working agreements

- Never edit `data/raw/`. Generated tables go to `data/processed/`.
- Never invent data or findings. Missing inputs show a setup message.
- Every flag traces to a named column and a visible threshold.
