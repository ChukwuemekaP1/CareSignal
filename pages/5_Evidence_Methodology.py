"""Evidence & Methodology: definitions, live thresholds and limitations."""

import pandas as pd
import streamlit as st

from src import capacity, validate, workforce
from src.ui import footer, get_data, hero, synthetic_banner

data = get_data()
tables, quarterly, staff, ranking = (data["tables"], data["quarterly"],
                                     data["workforce"], data["ranking"])
t = data["thresholds"]

hero("📐 Evidence & Methodology", "Every cutoff, grain rule and caveat behind the numbers.")
synthetic_banner()

st.subheader("Active screening thresholds")
st.caption("Read live from the analytical engine — these are the exact values the radar applies. "
           "Scenario screening values, not clinical standards.")
st.table(pd.DataFrame([
    {"Signal": "ICU strain", "Column": "icu_occupancy_pct",
     "Red": f"> {t.icu_red:g}", "Amber": f"{t.icu_amber_low:g}–{t.icu_red:g}"},
    {"Signal": "ED pressure", "Column": "ed_4hr_pct",
     "Red": f"< {t.ed_red:g}", "Amber": f"{t.ed_red:g}–{t.ed_amber_high:g}"},
    {"Signal": "Elective backlog", "Column": "elective_wait_weeks ÷ 2019 baseline",
     "Red": f"> {t.elective_red_ratio:g}×", "Amber": f"{t.elective_amber_low_ratio:g}–{t.elective_red_ratio:g}×"},
    {"Signal": "Vacancies", "Column": "vacancy_rate_pct",
     "Red": f"> {t.vacancy_red:g}", "Amber": f"{t.vacancy_amber_low:g}–{t.vacancy_red:g}"},
    {"Signal": "Burnout", "Column": "burnout_index",
     "Red": f"> {t.burnout_red:g}", "Amber": f"{t.burnout_amber_low:g}–{t.burnout_red:g}"},
]))
st.markdown("Boundary convention: red cutoffs are exclusive (above/below); amber bands include both "
            "endpoints. Red and amber counts are reported separately and never combined into one score.")

st.subheader("Grain rules")
st.markdown("- Clinical fronts count **quarters** (up to 28 per region); workforce fronts count "
            "**survey years** (up to 7). Annual rows are never expanded to quarterly grain."
            "\n- Each elective baseline is the region's mean over its four 2019 quarters; regions "
            "without cover report **unavailable**, never green."
            f"\n- This build: {int(ranking['red_flags'].sum()):,} red and "
            f"{int(ranking['amber_flags'].sum()):,} amber cells across 212 regions, "
            f"{int(ranking['unavailable_cells'].sum())} unavailable.")

st.subheader("Data integrity right now")
report = validate.validate_all(tables)
rows = [{"Check": name, "Result": "✅ pass" if not issues else f"❌ {len(issues)} issue(s)",
         "Detail": "; ".join(issues) if issues else "—"} for name, issues in report.items()]
st.table(pd.DataFrame(rows))

st.subheader("Headline evidence (recomputed live)")
ed = capacity.by_phase(quarterly, "ed_4hr_pct")
st.markdown(f"- ED post-phase mean is "
            f"{ed.loc['Post-Pandemic', 'mean'] - ed.loc['Pre-Pandemic', 'mean']:+.1f}pp vs pre-pandemic; "
            f"ICU returned to baseline — the masking pattern behind the radar."
            f"\n- Burnout peaked in {workforce.peak_year(staff, 'burnout_index')} and "
            f"vacancies in {workforce.peak_year(staff, 'vacancy_rate_pct')} — both in the labelled Recovery year.")

st.subheader("Limitations")
st.markdown("- Crude rates (mortality, cardiovascular, cancer) confound population age; only diabetes is age-adjusted."
            "\n- Workforce values are annual Q4 snapshots; within-year timing is invisible."
            "\n- Correlations are ecological and descriptive, never causal."
            "\n- Eastern Mediterranean and South-East Asia each equal one country."
            "\n- No supply-availability, stockout, wastage, procurement or emissions columns exist in this data."
            "\n- Full detail: `docs/DATA_QUALITY_REPORT.md`, `docs/ANALYTICAL_FINDINGS.md`, "
            "`docs/PROBLEM_DEFINITION.md`, `docs/METHODOLOGY.md`.")

footer()
