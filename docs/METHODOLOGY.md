# CareSignal — Methodology

## Principles

1. Synthetic data is labelled synthetic on every screen that shows it.
2. Thresholds are transparent and adjustable. Every flag can be traced to a named column and a visible cutoff.
3. No invented scores. The radar counts overlapping threshold breaches; it never blends indicators into a hidden composite.
4. No fabricated findings. Missing data produces a setup message, never placeholder results.

## Planned pressure signals

Each signal is a simple, explainable rule over one column in a single quarter:

| Signal | Column | Direction | Default threshold |
| :----- | :----- | :-------- | :---------------- |
| ICU strain | `icu_occupancy_pct` | At or above | 90% |
| ED pressure | `ed_4hr_pct` | At or below | 75% |
| Elective backlog | `elective_wait_weeks` | At or above | 12 weeks |
| Staff vacancies | `vacancy_rate_pct` | At or above | 10% |
| Staff burnout | `burnout_index` | At or above | 60 points |

Workforce rows are annual (Q4 survey), so workforce signals carry forward within their survey year and are marked as annual when joined to quarterly performance rows.

## Planned radar rule

A region-quarter is on the radar when it breaches thresholds in at least two of the four fronts (ICU, ED, elective, workforce). The workforce front counts as breached when either vacancies or burnout breaches. Users can change every threshold and the minimum-fronts rule; the app always displays the active settings next to the results.

## Planned validation

- Row-count checks against the dictionary (32 / 28 / 212 / 5,936 / 1,484).
- Key-integrity checks on `system_id`, `country_id` and `date_id` joins.
- Range checks (percents within 0–100, weeks non-negative).
- Sensitivity runs: re-run the radar under stricter and looser threshold scenarios and report how the flagged set changes.

## Status

Shell stage. This document describes intent only; no analytical module exists yet and no results have been produced.
