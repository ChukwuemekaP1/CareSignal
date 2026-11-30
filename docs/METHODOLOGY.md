# CareSignal — Methodology (Implemented Engine)

## Principles

1. Synthetic data is labelled synthetic on every screen and in every output.
2. Thresholds are transparent and configurable. Every flag traces to one named column, one value and one visible cutoff.
3. No invented scores. The radar reports separate red and amber counts; it never blends indicators into a weighted composite.
4. Missing data is reported as unavailable, never treated as normal and never filled with placeholders.

## Pressure signals (scenario screening thresholds, not clinical standards)

| Signal | Column | Grain | Red | Amber | Green |
| :----- | :----- | :---- | :-- | :---- | :---- |
| ICU strain | `icu_occupancy_pct` | Quarterly | Above 85 | 80–85 inclusive | Below 80 |
| ED pressure | `ed_4hr_pct` | Quarterly | Below 70 | 70–75 inclusive | Above 75 |
| Elective backlog | `elective_wait_weeks` vs 2019 baseline | Quarterly | Above 1.5× | 1.1–1.5× inclusive | Below 1.1× |
| Staff vacancies | `vacancy_rate_pct` | Annual | Above 10 | 7–10 inclusive | Below 7 |
| Staff burnout | `burnout_index` | Annual | Above 70 | 60–70 inclusive | Below 60 |

Boundary convention: "above"/"below" are exclusive red cutoffs; amber bands include both endpoints. All cutoffs live in `src/thresholds.py` (`Thresholds`, `with_overrides`) and every radar function accepts an override set.

## Elective baseline

Each region's baseline is the mean of its four 2019 quarters (`src/panel.py:elective_baseline_2019`). A region with no 2019 cover, a missing baseline or a zero baseline gets "unavailable" elective flags and `elective_baseline_available = False` in the ranking — never green.

## Aggregation grain

Clinical fronts count quarters (of up to 28 per region); workforce fronts count survey years (of up to 7). Annual workforce rows are never expanded to quarterly grain and never enter quarterly significance tests. The ranking row is one region: `system_id`, identity columns, six red/amber count pairs, baseline columns, an `unavailable_cells` count, and `red_flags` / `amber_flags` plain within-colour sums used only for sorting (red desc, amber desc, `system_id` asc). The two colour totals are never combined into one number.

## Module map

- `src/data_loader.py` — validated parquet first, raw CSV with explicit dtypes as fallback.
- `src/validate.py` — row counts, missing cells, primary keys, foreign keys, ranges; returns issues by check.
- `src/panel.py` — quarterly panel, annual workforce panel, 2019 baseline.
- `src/radar.py` — five flag functions plus `build_regional_ranking`.
- `src/capacity.py` — ICU/ED phase summaries, pre→acute deltas, quarterly trends, trough quarter.
- `src/elective.py` — 2019-vs-2021 comparison, per-region recovery gap, yearly trends.
- `src/workforce.py` — yearly trends, peak year, vacancy–burnout correlation (descriptive).
- `src/efficiency.py` — spend trends, length-of-stay/readmission null-check, spend–outcome correlations (descriptive, confounded).
- `src/equity.py` — group means with max–min gaps, highest/lowest regions.

## Validation and testing

`tests/` holds 17 pytest cases on hand-built fixtures: every red/amber/green boundary, every missing-input path, threshold overrides, ranking counts and sort order, and each integrity check's positive and negative paths. The ranking build is additionally cross-checked against the source data: all ten flag totals recomputed independently from the raw frames must equal the ranking column sums exactly (currently 4,993 red and 5,490 amber cells across 212 regions).

## Sensitivity

Re-run `build_regional_ranking` with `with_overrides(...)` under stricter and looser scenarios and report how the flagged set changes. The recommended first sensitivity trio is the default set, a strict set (ICU 90, ED 65, elective 2.0×/1.5×, vacancy 12/9, burnout 75/65) and a loose set (ICU 80, ED 75, elective 1.25×/1.05×, vacancy 8/5, burnout 65/55).

## Limitations

Crude rates (mortality, CVD, cancer) confound age structure; only diabetes is age-adjusted. Workforce values are annual Q4 snapshots. Correlations are ecological and descriptive, never causal. Single-country WHO groups equal one country. See `docs/DATA_QUALITY_REPORT.md` §9 for the full caveat list.

## Status

Implemented and tested: 10 `src/` modules, 17 passing tests, `outputs/analysis/regional_pressure_ranking.csv` built and verified against source data.
