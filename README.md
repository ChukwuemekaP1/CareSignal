# CareSignal

Data analysis project: UK and Global Health System Performance, 2018–2024 (synthetic training data).

Remote: https://github.com/ChukwuemekaP1/CareSignal.git

## Project layout

- `data/raw/` — source CSVs (do not edit):
  - `country.csv` (32 countries)
  - `date.csv` (28 quarters)
  - `health_system.csv` (212 regions)
  - `fact_health_performance.csv` (5,936 rows)
  - `workforce.csv` (1,484 rows)
- `docs/` — `DATA_DICTIONARY.md`, `CHALLENGE_BRIEF.docx`
- `notebooks/` — analysis notebooks
- `src/` — reusable analysis code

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
```
