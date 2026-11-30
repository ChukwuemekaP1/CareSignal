# CareSignal — Team Tasks

## Done (shell stage)

- [x] Repository structure: `app.py`, `src/`, `pages/`, `data/raw/`, `data/processed/`, `outputs/analysis/`, `tests/`, `docs/`
- [x] `requirements.txt`, `.gitignore`, `README.md`
- [x] `docs/PROJECT_BRIEF.md`, `docs/METHODOLOGY.md`, `docs/TEAM_TASKS.md`
- [x] `app.py` shell with navigation, synthetic labels and data-availability checks
- [x] App starts with `streamlit run app.py`

## Next: data layer (`src/`)

- [ ] `src/data_loader.py` — load the five CSVs with dtype handling and clear errors
- [ ] `src/validate.py` — row counts, key integrity, range checks
- [ ] `src/preprocess.py` — quarterly panel joining performance, workforce, system, country, date

## Next: radar module (`src/` + `pages/`)

- [ ] `src/radar.py` — four-front threshold breaches and overlap rule (no composite score)
- [ ] Radar page — threshold controls, flagged regions table, sensitivity scenarios
- [ ] Recovery page — pre/during/post pandemic comparisons per region and country

## Next: quality and delivery

- [ ] `tests/` — data-presence test, loader test, radar-rule test on hand-built fixtures
- [ ] README run instructions verified on a fresh checkout
- [ ] Final pass: every chart labelled synthetic, every threshold visible

## Working agreements

- Never edit `data/raw/`. Generated tables go to `data/processed/`.
- Never invent data or findings. Missing inputs show a setup message.
- Every flag traces to a named column and a visible threshold.
