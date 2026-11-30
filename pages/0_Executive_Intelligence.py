"""Executive Intelligence: KPIs, headline findings and overall trends."""

import plotly.express as px
import streamlit as st

from src import capacity, elective, workforce
from src.ui import footer, get_data, hero, kpi_card, synthetic_banner

data = get_data()
quarterly, staff, ranking = data["quarterly"], data["workforce"], data["ranking"]

hero("🧭 Executive Intelligence",
     "Where recovery has stalled, in one view — 32 countries, 212 regions, 2018–2024.")
synthetic_banner()

ed_phase = capacity.by_phase(quarterly, "ed_4hr_pct")
el_phase = capacity.by_phase(quarterly, "elective_wait_weeks")
burnout = workforce.yearly_trend(staff, "burnout_index")
vacancy = workforce.yearly_trend(staff, "vacancy_rate_pct")

ed_gap = ed_phase.loc["Post-Pandemic", "mean"] - ed_phase.loc["Pre-Pandemic", "mean"]
el_gap = el_phase.loc["Post-Pandemic", "mean"] - el_phase.loc["Pre-Pandemic", "mean"]

cols = st.columns(4)
with cols[0]:
    kpi_card("ED 4-hour, post vs pre", f"{ed_gap:+.1f} pp",
             f"{ed_phase.loc['Post-Pandemic', 'mean']:.1f}% vs "
             f"{ed_phase.loc['Pre-Pandemic', 'mean']:.1f}%")
with cols[1]:
    kpi_card("Elective waits, post vs pre", f"{el_gap:+.1f} wks",
             f"{el_phase.loc['Post-Pandemic', 'mean']:.1f} vs "
             f"{el_phase.loc['Pre-Pandemic', 'mean']:.1f} wks")
with cols[2]:
    kpi_card("Burnout 2024 vs 2019", f"{burnout.loc[2024] - burnout.loc[2019]:+.1f} pts",
             f"{burnout.loc[2024]:.1f} vs {burnout.loc[2019]:.1f} index")
with cols[3]:
    kpi_card("Vacancy 2024 vs 2019", f"{vacancy.loc[2024] - vacancy.loc[2019]:+.1f} pp",
             f"{vacancy.loc[2024]:.1f}% vs {vacancy.loc[2019]:.1f}%")

st.subheader("Headline findings")
st.markdown(
    f"- ICU pressure fully normalized, masking the stall: post-phase ICU matches pre-phase, "
    f"while ED sits **{ed_gap:.1f}pp lower** and waits **{el_gap:.1f} weeks higher**."
    f"\n- Workforce strain peaked during the labelled Recovery year (burnout "
    f"{burnout.loc[2022]:.1f} in 2022) and both vacancies and burnout remain above 2019."
    f"\n- The radar counts **{int(ranking['red_flags'].sum()):,} red** and "
    f"**{int(ranking['amber_flags'].sum()):,} amber** region-period flags — "
    f"{int((ranking['red_flags'] > 0).sum())} of 212 regions carry at least one red."
)

st.subheader("Recommendations")
fronts_red = ((ranking["icu_red_quarters"] > 0).astype(int)
              + (ranking["ed_red_quarters"] > 0).astype(int)
              + (ranking["elective_red_quarters"] > 0).astype(int)
              + (((ranking["vacancy_red_years"] > 0)
                  | (ranking["burnout_red_years"] > 0)).astype(int)))
multi = int((fronts_red >= 3).sum())
gap = elective.recovery_gap(quarterly, year=2024)
unrecovered = 1.0 - gap["recovered"].mean()
st.markdown(
    f"1. **Joint service-and-workforce reviews for {multi} multi-front regions** — red on "
    f"three or more of ICU, ED, elective and workforce. Single-metric fixes will miss the overlap."
    f"\n2. **Elective recovery plans where the backlog never cleared ({unrecovered:.0%} of regions "
    f"still above 1.1× their 2019 baseline in 2024)** — fund clearance alongside ED flow work, "
    f"since both degraded together."
    f"\n3. **Retain before recruiting: vacancies and burnout peaked together in 2022 and both "
    f"remain above 2019** — staffing growth alone did not restore availability."
    "\nCaveat: all patterns are synthetic-scenario evidence for planning discussion, not causal proof.")

st.subheader("Overall trends")
metric = st.selectbox("Metric", ["ed_4hr_pct", "elective_wait_weeks", "icu_occupancy_pct"],
                      format_func={"ed_4hr_pct": "ED 4-hour %", "elective_wait_weeks": "Elective waits (wks)",
                                   "icu_occupancy_pct": "ICU occupancy %"}.get,
                      help="Panel mean per quarter, computed by the analytical engine.")
trend = capacity.quarterly_trend(quarterly, metric)
fig = px.line(trend, x="year_quarter", y=metric, markers=True,
              title=f"Panel mean per quarter — {metric} (synthetic data)")
fig.update_layout(xaxis_title="Quarter", yaxis_title=metric, height=380,
                  margin=dict(l=20, r=20, t=50, b=20))
st.plotly_chart(fig, width="stretch")

st.subheader("Highest-pressure regions")
top = ranking.head(10)[["system_name", "country_name", "red_flags", "amber_flags"]]
fig2 = px.bar(top.sort_values("red_flags"), x="red_flags", y="system_name",
              orientation="h", color="amber_flags",
              title="Top 10 regions by red-flag count (amber shown as colour)",
              labels={"red_flags": "Red flags", "system_name": "Region",
                      "amber_flags": "Amber flags"})
fig2.update_layout(height=420, margin=dict(l=20, r=20, t=50, b=20))
st.plotly_chart(fig2, width="stretch")
st.caption("Red and amber are separate counts, never combined into one score. "
           "Open the Regional Pressure Radar for filters and drill-down.")

footer()
