# CareSignal — Problem Definition

## The problem

Regional health planners cannot see where post-pandemic recovery has stalled. Headline capacity looks normal again, yet emergency performance, elective backlogs and workforce strain remain jointly degraded years after the acute phase — and existing views track each metric in isolation, so the overlap stays invisible until it becomes a crisis.

## Evidence (all synthetic training data, from `outputs/analysis/exploratory_analysis.csv`)

- ICU occupancy — the classic pressure gauge — fully normalized (72.3% pre → 72.2% post), signalling "all clear."
- Behind it, ED 4-hour performance troughed a year after the acute phase (worst quarters 2021 Q4–2022 Q4) and post-phase performance sits 10.8pp below pre-pandemic (70.3% vs 81.1%).
- Elective waits sit 34% above pre-pandemic in the post phase (12.24 vs 9.15 wks); the UK never recovered at all (2024 waits double 2019: 15.49 vs 7.8 wks).
- Workforce strain peaked during the labelled Recovery year: vacancies 11.1% and burnout 72.3 in 2022, both still above 2019 in 2024; UK vacancies run roughly double the EU in every year.
- Vacancy and burnout move together (r = 0.58) and coincide with the ED trough — overlapping, not isolated, pressure.

The pattern is consistent: the shock passed, the recovery stalled, and the stall is worst where service pressure and workforce pressure coincide.

## Target users

- Regional health authority planners deciding where to direct recovery funding and support (the brief's board audience).
- Healthcare operations analysts producing the evidence-led review for procurement, capacity and sustainability decisions.
- Service managers who need an early, explainable flag for their own region before the board asks.

## Why CareSignal can address it

The failure mode is fragmented visibility: ICU says fine, ED says strained, waits say backlogged, the staff survey says exhausted — no single view combines them. CareSignal's Regional Pressure Radar does exactly that combination with transparent scenario thresholds and per-flag evidence (column, value, cutoff, quarter), plus recovery tracking that compares each region against its own pre-pandemic baseline instead of a national average. No black-box score is needed because the evidence pattern is already decisive; the product's job is to make the overlap visible, explainable and actionable.
