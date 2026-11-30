# CareSignal — Regional Healthcare Pressure & Recovery Intelligence

10Alytics Global Goals Hackathon 2026, Track 1: Health.

Regional planners cannot see where post-pandemic recovery has stalled: headline capacity looks normal while emergency performance, elective backlogs and workforce strain stay jointly degraded. CareSignal's Regional Pressure Radar surfaces that overlap with transparent scenario thresholds — never an invented AI score.

> All performance, workforce and spending figures are synthetic. They were simulated for a training challenge and must not be cited as real-world evidence. See [docs/DATA_DICTIONARY.md](docs/DATA_DICTIONARY.md).

Remote: https://github.com/ChukwuemekaP1/CareSignal.git

## Installation

Requirements: Python 3.10+ on Windows, macOS or Linux (verified on 3.14.7). From the project root:

```powershell
python -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt
```

(On macOS/Linux activate with `source .venv/bin/activate`, then `pip install -r requirements.txt`.)
Place the five challenge CSVs in `data/raw/` (already present in this checkout). The app reads the validated parquet in `data/processed/` when present and falls back to raw CSV otherwise.

## Execution

```powershell
.venv\Scripts\python -m streamlit run app.py
```

Then open http://localhost:8501 in a browser. The app has six sections: Executive Intelligence, Regional Pressure Radar, Capacity & Recovery, Workforce Sustainability, Resource Efficiency & Outcomes, and Evidence & Methodology.

Run the engine test suite with:

```powershell
.venv\Scripts\python -m pytest tests/ -q
```

## Project layout

- `app.py` — navigation shell and global design
- `pages/` — the six product sections (all calculations come from `src/`)
- `src/` — analytical engine: `thresholds`, `data_loader`, `validate`, `panel`, `radar`, `capacity`, `elective`, `workforce`, `efficiency`, `equity`, `ui`
- `tests/` — 22 pytest cases on hand-built fixtures plus loader tests
- `data/raw/` — source CSVs, never edited: `country.csv` (32), `date.csv` (28 quarters), `health_system.csv` (212 regions), `fact_health_performance.csv` (5,936 rows), `workforce.csv` (1,484 rows)
- `data/processed/` — generated validated parquet (git-ignored)
- `outputs/analysis/` — generated `data_quality_summary.csv`, `exploratory_analysis.csv`, `regional_pressure_ranking.csv` (git-ignored)
- `docs/` — brief, dictionary, quality report, findings, problem definition, methodology, executive summary, team tasks
- `notebooks/` — exploratory analysis notebooks

## Data model

Grain: one row per region per quarter (performance, 2018 Q1–2024 Q4) and one row per region per survey year (workforce, Q4 fieldwork). Every fact row carries `system_id`, `country_id` and `date_id`; the fact row's country always equals its region's country, so the `health_system → country` path stays inactive. Workforce joins on `(system_id, year)` and is never expanded to quarterly grain.

## Method and limitations in brief

Red/amber screening bands (scenario values, not clinical standards): ICU above 85 / 80–85; ED below 70 / 70–75; elective waits above 1.5× / 1.1–1.5× the region's 2019 mean; vacancies above 10 / 7–10; burnout above 70 / 60–70. Red and amber counts stay separate. Crude rates confound population age (only diabetes is age-adjusted); correlations are descriptive, never causal; no supply, stockout, waste, procurement or emissions columns exist. Full detail in [docs/METHODOLOGY.md](docs/METHODOLOGY.md) and the in-app Evidence & Methodology section.
