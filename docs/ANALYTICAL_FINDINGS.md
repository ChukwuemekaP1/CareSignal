# CareSignal — Analytical Findings (Exploratory)

Evidence-led exploration of the validated parquet datasets. All figures are synthetic training data, never real-world statistics. Every number below reproduces from `data/processed/*.parquet`; cell-level statistics live in `outputs/analysis/exploratory_analysis.csv` (87 rows: 13 quarterly metrics × 4 phases plus 5 annual metrics × 7 years, each with n, mean, median, quartiles, min, max).

Panel means are region-quarter means (n = 1,908 pre / 1,272 acute / 1,060 recovery / 1,696 post). Workforce means are region-year means (n = 212 per year). Associations are descriptive only; nothing here claims causation.

## 1. Acute capacity pressure: ICU and ED

ICU occupancy spiked and cleared: 72.3% pre → 81.8% acute (+9.5pp) → 76.3% recovery → 72.2% post, returning to baseline. Country shocks vary enormously: Egypt +19.9pp at the top, Australia +0.5pp at the bottom; the UK rose +8.3pp, below the +9.5pp panel shift. The five highest region-quarters (94.0–94.2%) all fall in 2020 Q2–2021 Q1, in Spain and UK regions.

ED 4-hour performance behaved differently and worse: 81.1% pre → 77.4% acute → 65.1% recovery → 70.3% post. The trough lags the pandemic: the five worst quarters are 2021 Q4 through 2022 Q4 (2022 Q3 lowest at 64.6%), and post-pandemic ED sits 10.8pp below its pre-pandemic level. Every WHO region bottoms in the Recovery phase. The five lowest region-quarters (31.8–37.3%) are all Rwanda regions in 2021 Q4–2022 Q3. Respiratory illness, by contrast, fully normalized (8.88 → 10.69 → 9.38 → 8.86).

Limitations: ICU and ED are quarterly averages that hide within-quarter peaks. Regional extremes (Rwanda ED, Egypt ICU jump) are simulation draws, not evidence about real systems.

## 2. Elective backlog and recovery

Elective waits nearly doubled then only partly recovered: 9.15 wks pre → 15.16 acute → 15.03 recovery → 12.24 post (+34% above pre). Comparing 2019 (9.43) with 2021 (17.71), the mean country rise is +8.3 wks but the spread is wide: France +21.6 wks is an extreme outlier (France Region 05 holds the four worst region-quarters, peaking at 45.2 wks in 2021 Q1), while a Western Pacific cluster barely moved (New Zealand +1.2, Japan +2.3, South Korea +2.6, China +2.8, Australia +3.3).

Recovery paths diverge. Sweden, Norway, Denmark, Finland and Germany all fell quarter-by-quarter through 2022 to a plateau near 8.5–9.5 wks. The EU average peaked at 19.2 wks in 2021 and fell to 11.5 by 2024. The UK never turned: 7.8 (2019) → 13.9 (2021) → 15.1 → 15.8 → 15.5 (2024), roughly double its 2019 level three years after the acute phase.

Limitations: waits are medians per region-quarter; the distribution of longest waiters is invisible. France Region 05 dominates the upper tail and should be checked before any pooled modelling.

## 3. Workforce sustainability

Headcount grew while availability shrank. Doctors rose 2.96 → 3.15 and nurses 8.85 → 9.36 per 1,000 from 2018 to 2024, yet vacancy rates climbed 6.8% (2018) → 11.1% (2022) → 8.0% (2024) and burnout climbed 58.1 → 72.3 (2022) → 63.7. Both peaked in 2022 — the labelled Recovery year — and 2024 remains above 2019 on both (vacancy +0.9pp, burnout +3.6 points). Vacancy and burnout correlate moderately across the 1,484 survey rows (Pearson 0.58, Spearman 0.60): association, not cause. International recruitment is flat near 16% throughout and explains nothing.

The UK is again the outlier: vacancy 9.9% (2019) → 16.7% (2022) → 13.6% (2024), roughly double the EU (6.5% → 9.7% → 7.2%) in every year. UK burnout fell only 74.1 → 69.9 from 2022 to 2024 while other high-income countries fell 72.2 → 63.4. Highest-burnout regions scatter across China, Germany, Sweden and the US (81.5–86.2, all 2021–2022).

Limitations: annual Q4 fieldwork cannot place the true 2022 peak within the year, and survey-year values must never be treated as independent quarterly observations.

## 4. Resource efficiency

Spending rises secularly with no phase pattern: $4,373 pre → $4,668 acute → $4,902 recovery → $5,181 post (+18.5%). The UK spends less per person than the EU in the whole period ($4,781 vs $5,537) and in every single year, while carrying worse waits and vacancies (see §2–3) — a contrast worth displaying, not a causal claim. Across the 212 region means, spend correlates −0.50 with elective waits (higher-spend regions wait less; heavily confounded by income group), +0.27 with crude mortality (age-confounded, see below) and −0.06 with readmissions (no relationship).

Length of stay (7.32 → 7.35 → 7.31 → 7.32 days) and readmissions (13.27 → 13.19 → 13.25 → 13.25%) do not move with the pandemic at all. Per the brief, that null is itself a finding: neither metric carries a recovery signal in this scenario.

Limitations: spend is annualised per-quarter reporting, not audited expenditure. Crude mortality mixes age structure with care; the +0.27 spend correlation likely reflects older populations in high-spend countries.

## 5. Regional differences and disease indicators

ICU/ED/elective phase shapes are similar across WHO regions; levels differ. Africa and South-East Asia run the lowest ED performance (post-phase 59.7% and 61.0% vs Europe 73.8%), and Africa carries the highest elective waits in recovery (18.8 wks). Single-country regions (Eastern Mediterranean = Egypt, South-East Asia = India) must be labelled as one country, not a regional average. Excess mortality stays elevated post-phase everywhere (10.3 vs 0.1 pre), with the 2022–2024 methodology caveat from the dictionary.

Disease indicators show secular drift, not pandemic response: cardiovascular prevalence rises in every WHO region from 2018 to 2024 (+0.80 to +1.15pp), diabetes likewise (+0.66 to +0.77pp). Recorded cancer incidence rises in high-income countries (664.9 → 688.5/100k) but falls in low-income countries (77.1 → 68.4) — "recorded" here plausibly measures detection capacity rather than true incidence, so the gap must not be presented as a health advantage.

Limitations: CVD and cancer are crude all-age rates; cross-region and cross-income comparisons inherit age-structure differences. Only diabetes is age-adjusted.

## Cross-cutting read

The acute shock resolved (ICU, respiratory illness back to baseline) but recovery stalled: ED performance troughed a year after the acute phase and never returned (−10.8pp), elective waits sit +34% above pre-pandemic, and workforce strain peaked during "Recovery" and persists. The binding constraint pattern — degraded ED plus backlog plus vacancies plus burnout coinciding in the same systems and years (UK most extremely) — is exactly what the Regional Pressure Radar is built to surface.
