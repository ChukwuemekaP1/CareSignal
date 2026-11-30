# CareSignal — Project Brief

10Alytics Global Goals Hackathon 2026, Track 1: Health.

## Product

Regional Healthcare Pressure & Recovery Intelligence.

CareSignal helps planners see where healthcare pressure concentrates across regions and quarters, and how systems recover after the acute pandemic phase. The audience is regional health planners and policy teams who need a transparent, explainable view — not a black-box score.

## Central feature: Regional Pressure Radar

The radar flags regions with overlapping pressure on four fronts:

1. ICU strain (`icu_occupancy_pct`)
2. Emergency department pressure (`ed_4hr_pct`)
3. Elective waiting lists (`elective_wait_weeks`)
4. Workforce pressure (`vacancy_rate_pct`, `burnout_index`)

A region appears on the radar only when it breaches user-visible thresholds on more than one front in the same quarter. Every threshold is shown on screen and adjustable. There is no composite AI score and no hidden weighting.

## Data

Synthetic training data: UK and Global Health System Performance, 2018 to 2024, reported by calendar quarter. All performance, workforce and spending figures are simulated and must not be cited as real-world evidence.

| Table | File | Grain | Rows |
| :---- | :--- | :---- | :--- |
| country | `data/raw/country.csv` | One row per country | 32 |
| date | `data/raw/date.csv` | One row per quarter | 28 |
| health_system | `data/raw/health_system.csv` | One row per region | 212 |
| health_performance | `data/raw/fact_health_performance.csv` | One row per region per quarter | 5,936 |
| workforce | `data/raw/workforce.csv` | One row per region per survey year | 1,484 |

Pandemic phases: Pre-Pandemic (2018 Q1–2020 Q1), Acute Pandemic (2020 Q2–2021 Q3), Recovery (2021 Q4–2022 Q4), Post-Pandemic (2023 Q1–2024 Q4). Full column definitions live in `docs/DATA_DICTIONARY.md`.

## Scope for this build

Application shell only: navigation, synthetic-data labelling, data-availability checks and threshold controls. No analytical modules, no findings and no fabricated charts. If a CSV is absent, the app shows a setup message instead of results.
