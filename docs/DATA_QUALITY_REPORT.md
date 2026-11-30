# CareSignal — Data Quality Report

Audited 2026-11-30 against `data/raw/*.csv`. Raw files were never modified; every check below ran on read-only loads (pandas, UTF-8-SIG).

> The dataset is synthetic. Every figure below describes simulated training data. Nothing in this report is a real-world national statistic.

## Verdict

Clean. Zero missing cells, zero duplicate rows, all primary keys unique, zero orphaned foreign keys, all ranges valid, all categories match the dictionary, and both grain identities hold exactly (212 × 28 = 5,936; 212 × 7 = 1,484). No cleaning was required. Nothing in the data blocks analysis, but the design caveats in §7 can silently invalidate naive analysis if ignored.

## 1. Tables, grain and keys

| Table | File | Grain | Rows × Cols | Primary key | PK unique | Missing | Dup rows |
| :---- | :--- | :---- | :---------- | :---------- | :-------- | :------ | :------- |
| country | `country.csv` | One row per country | 32 × 9 | `country_id` 1–32 | Yes | 0 | 0 |
| date | `date.csv` | One row per quarter | 28 × 9 | `date_id` 1–28 | Yes | 0 | 0 |
| health_system | `health_system.csv` | One row per region | 212 × 7 | `system_id` 1–212 | Yes | 0 | 0 |
| health_performance | `fact_health_performance.csv` | One row per region per quarter | 5,936 × 17 | `perf_id` 1–5,936 | Yes | 0 | 0 |
| workforce | `workforce.csv` | One row per region per survey year | 1,484 × 10 | `workforce_id` 1–1,484 | Yes | 0 | 0 |

Natural keys also verified unique: `(system_id, date_id)` in performance, `(system_id, survey_year)` in workforce. The panel is complete: every one of the 212 regions has exactly 28 quarters and exactly 7 survey years.

## 2. Observed schema (pandas dtypes)

- country: 2× int64, 1× float64 (`population_millions`), 2× bool (`is_oecd_member`, `is_eu_member`), 4× str.
- date: 3× int64, 2× bool-as-str (`is_acute_pandemic` parses bool), 4× str. Quarter dates parse as dates with start < end on all 28 rows.
- health_system: 4× int64, 3× str.
- fact_health_performance: 4× int64 keys, 12× float64, 1× int64 (`health_spend_per_capita_usd`, 0 decimals as documented).
- workforce: 5× int64, 5× float64.

Loader note: `quarter_start_date` / `quarter_end_date` arrive as strings and need explicit date parsing; booleans arrive as TRUE/FALSE strings in some readers and need coercion.

## 3. Relationships

All seven foreign-key paths return zero orphans. The fact row's `country_id` always equals its region's `country_id` (5,936/5,936 and 1,484/1,484), so the `health_system → country` path must stay inactive or be omitted to avoid an ambiguous filter path. Every workforce row points at Q4 of its own `survey_year` (1,484/1,484).

## 4. Ranges (observed min–max, violations)

All 19 bounded measures return zero violations. Observed spans:

- ICU occupancy 42.8–94.2 · ED 4hr 31.8–92.6 · elective waits 4.2–45.2 wks · beds 0.24–14.6
- Readmission 7.8–21.2 · length of stay 3.4–21.7 d · respiratory 3.76–14.69
- CVD prevalence 1.72–14.45 · diabetes 1.15–21.77 · cancer 34.9–895.7/100k · mortality 4.53–14.64/1,000
- Spend $23–$13,988 per capita · doctors 0.05–6.17 · nurses 0.54–21.06
- Vacancy 2.8–25.6 · burnout 48.1–86.2 · international recruitment 0.3–51.5
- Excess mortality −15.5 to +100.1 (unbounded by design; negatives are valid)
- Region population 260–575,240 thousand · hospitals per region 3–26,297

## 5. Categories

Exact match to the dictionary, no stray values: 6 WHO regions, 4 income groups, 5 healthcare models, 4 area types, 4 pandemic phases, booleans strictly TRUE/FALSE. Region counts per country match exactly: 12 regions × 2 countries, 8 × 17, 4 × 13.

## 6. Coverage

28 quarters (2018 Q1–2024 Q4, 4 per year), 7 survey years (2018–2024), 212 regions across 32 countries. Coverage is total: no gaps, no partial region histories.

## 7. Quarterly vs annual — binding rule

Performance is quarterly; workforce is annual (Q4 fieldwork). Join workforce to performance on `(system_id, year)` and label it annual. Never expand the 1,484 annual rows into quarterly rows and never treat carried-forward workforce values as independent quarterly measurements (no quarterly N, no quarterly significance tests on workforce columns).

## 8. Threshold suitability (observed breach rates at METHODOLOGY defaults)

| Signal | Default | Median | Breach rate | Read |
| :----- | :------ | :----- | :---------- | :--- |
| ICU ≥ | 90% | 75.5 | 2.1% of 5,936 | Selective; good discriminator |
| ED ≤ | 75% | 75.6 | 48.1% | Sits on the median; flags half the panel |
| Elective ≥ | 12 wks | 11.5 | 45.8% | Near the median; flags nearly half |
| Vacancy ≥ | 10% | 8.0 | 26.5% of 1,484 | Reasonable single-front selectivity |
| Burnout ≥ | 60 | 65.3 | 78.6% | Near p25; flags most survey rows |

The ≥2-fronts overlap rule still discriminates under these defaults, but ED, elective and burnout flags are weak in isolation. If the team wants each front near ~25% selectivity, quartile-implied candidates are ED ≤ 70, elective ≥ 15 wks, burnout ≥ 70 (ICU ≥ 90 and vacancy ≥ 10 unchanged). Decision needed before the radar module is built; whatever is chosen must appear next to every result.

> Superseded: the implemented radar (see `docs/METHODOLOGY.md`) uses red/amber bands — ICU 85/80–85, ED 70/70–75, elective 1.5×/1.1–1.5× of 2019 baseline, vacancy 10/7–10, burnout 70/60–70. The breach rates above remain valid historical calibration at the audit-stage defaults.

## 9. Design caveats that could invalidate analysis

1. Crude vs adjusted rates: CVD prevalence, cancer incidence and mortality are crude (age-confounded); only diabetes is age-adjusted. Cross-country comparisons of crude rates partly measure population age.
2. No seasonality by design: quarter-to-quarter movement is trend plus pandemic phase. Do not test for winter effects.
3. No area gradient by design: `area_type` splits population and hospitals only. A null urban/rural finding in rates is construction, not discovery.
4. Single-country regions: Eastern Mediterranean (Egypt) and South-East Asia (India) averages equal one country. Label them as such.
5. Excess mortality 2022–2024 is centred on published estimates and 2024 is partial-year. Phase comparisons spanning 2021→2022 mix methods.
6. Burnout never approaches 0 (observed floor 48.1). Interpret it relatively, never as absolute absence of strain.
7. Spend spans three orders of magnitude ($23–$13,988). Use log scales or within-group cuts; raw cross-income means mislead.
8. No supply-availability, stockout, wastage, procurement or environmental/emissions columns exist, although the brief title names them. Those deliverables are out of scope for this data.
9. The upstream dataset README (reference sources, licence) was never shipped. Reuse terms are unconfirmed.

## 10. Cleaning transformations

None. No rows added, removed or altered; no cells imputed or recoded; no categories collapsed. `data/processed/*.parquet` are dtype-standardised copies (bool/boolean, int64, float64, parsed dates) written for fast typed loads, with identical values to raw. Any future transformation must be appended here with its reason.

## 11. Artefacts

- `outputs/analysis/data_quality_summary.csv` — per-table rows, columns, missing, duplicates, key uniqueness.
- `data/processed/{country,date,health_system,fact_health_performance,workforce}.parquet` — validated copies.
- Raw CSVs untouched; row counts re-verified after all writes.
