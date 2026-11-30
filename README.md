# CareSignal — Regional Healthcare Pressure & Recovery Intelligence

10Alytics Global Goals Hackathon 2026, Track 1: Health.

Data analysis project: UK and Global Health System Performance, 2018–2024 (synthetic training data).

> All performance, workforce and spending figures are synthetic. They were simulated for a training challenge and must not be cited as real-world evidence. See [docs/DATA_DICTIONARY.md](docs/DATA_DICTIONARY.md).

Remote: https://github.com/ChukwuemekaP1/CareSignal.git

## Product

Regional Healthcare Pressure & Recovery Intelligence. The central feature is the Regional Pressure Radar: it flags regions where ICU strain, ED pressure, elective waiting lists and workforce pressure overlap, using transparent scenario thresholds — never an invented AI score.

## Project layout

- `app.py` — Streamlit application shell and navigation
- `src/` — reusable analysis code (modules land here next)
- `pages/` — future Streamlit pages
- `data/raw/` — source CSVs (do not edit):
  - `country.csv` (32 countries)
  - `date.csv` (28 quarters)
  - `health_system.csv` (212 regions)
  - `fact_health_performance.csv` (5,936 rows)
  - `workforce.csv` (1,484 rows)
- `data/processed/` — generated, analysis-ready tables (git-ignored)
- `outputs/analysis/` — generated charts and exports (git-ignored)
- `tests/` — checks for data presence and app startup
- `docs/` — `DATA_DICTIONARY.md`, `CHALLENGE_BRIEF.docx`, `PROJECT_BRIEF.md`, `METHODOLOGY.md`, `TEAM_TASKS.md`
- `notebooks/` — exploratory analysis notebooks

## Relationships

- `fact_health_performance.system_id → health_system.system_id` (many-to-one)
- `fact_health_performance.country_id → country.country_id`
- `fact_health_performance.date_id → date.date_id`
- `workforce.system_id → health_system.system_id`
- `workforce.country_id → country.country_id`
- `workforce.date_id → date.date_id`

## Start

```powershell
pip install -r requirements.txt
streamlit run app.py
```
