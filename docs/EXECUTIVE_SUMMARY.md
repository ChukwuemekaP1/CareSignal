# CareSignal — Executive Summary

## Problem

Post-pandemic recovery has stalled invisibly. Headline capacity (ICU occupancy) returned to its pre-pandemic level, while emergency performance, elective backlogs and workforce strain remain jointly degraded — and each metric is tracked in isolation, so the overlap escapes planners until it becomes a crisis.

## Evidence (synthetic training data)

- ICU normalized (72.3% → 72.2%) but ED 4-hour performance sits 10.8pp below pre-pandemic (70.3% vs 81.1%), troughing a year after the acute phase (worst quarters 2021 Q4–2022 Q4).
- Elective waits sit 34% above pre-pandemic (12.24 vs 9.15 wks); the UK never recovered (2024 waits double 2019).
- Vacancies (11.1%) and burnout (72.3) peaked in 2022, the labelled Recovery year, and both remain above 2019; UK vacancies run roughly double the EU every year.
- The radar counts 4,993 red and 5,490 amber region-period flags; length of stay, readmissions and international recruitment never move (measured nulls).

## Solution

CareSignal's Regional Pressure Radar combines five screening signals — ICU, ED, elective waits vs 2019 baseline, vacancies, burnout — into red/amber flags with per-flag evidence (column, value, cutoff, period). Transparent scenario thresholds, correct quarterly/annual grain, no composite score. Six-section Streamlit product: executive view, radar with drill-down, capacity, workforce, efficiency and evidence sections.

## Recommendations

1. Joint service-and-workforce reviews for regions red on three or more fronts — single-metric fixes miss the overlap.
2. Elective recovery plans where backlogs never cleared, paired with ED flow work since both degraded together.
3. Retain before recruiting: staffing headcount grew while availability shrank, so retention addresses the binding constraint.

Caveat: synthetic-scenario evidence for planning discussion, not causal proof. No supply, stockout, waste, procurement or emissions data exists to extend these findings.
