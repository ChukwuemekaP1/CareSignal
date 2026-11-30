"""Capacity & Recovery: ICU, ED and elective waiting-time analysis."""

import plotly.express as px
import streamlit as st

from src import capacity, elective
from src.ui import footer, get_data, hero, synthetic_banner

data = get_data()
quarterly = data["quarterly"]

hero("🏥 Capacity & Recovery", "How acute pressure spiked and cleared — and where elective recovery stalled.")
synthetic_banner()

metric = st.selectbox("Metric", ["icu_occupancy_pct", "ed_4hr_pct", "elective_wait_weeks"],
                      format_func={"icu_occupancy_pct": "ICU occupancy %", "ed_4hr_pct": "ED 4-hour %",
                                   "elective_wait_weeks": "Elective waits (wks)"}.get,
                      help="All cuts on this page follow the selected metric.")

st.subheader("Phase comparison")
phase = capacity.by_phase(quarterly, metric).reset_index()
fig = px.bar(phase, x="pandemic_phase", y="mean", error_y="max",
             title=f"Mean {metric} per phase with panel min–max (synthetic data)",
             labels={"pandemic_phase": "Phase", "mean": metric})
fig.update_layout(height=380, margin=dict(l=20, r=20, t=50, b=20))
st.plotly_chart(fig, width="stretch")
st.caption("Min–max whiskers show the full panel spread, not confidence intervals.")

st.subheader("Pre-pandemic to acute change by country")
delta = capacity.pre_acute_delta_by_country(quarterly, metric).reset_index()
fig2 = px.bar(delta, x="delta", y="country_name", orientation="h",
              title=f"Acute-minus-pre change in {metric} by country",
              labels={"delta": "Change", "country_name": "Country"})
fig2.update_layout(height=700, margin=dict(l=20, r=20, t=50, b=20))
st.plotly_chart(fig2, width="stretch")

st.subheader("Quarterly trend")
countries = st.multiselect("Countries (empty = whole panel)",
                           sorted(quarterly["country_name"].unique()),
                           help="The engine recomputes the quarterly trend on the filtered panel.")
frame = quarterly[quarterly["country_name"].isin(countries)] if countries else quarterly
trend = capacity.quarterly_trend(frame, metric)
fig3 = px.line(trend, x="year_quarter", y=metric, markers=True,
               title=f"{metric} per quarter (synthetic data)")
trough = capacity.worst_quarter(trend, metric, worst="min" if metric == "ed_4hr_pct" else "max")
fig3.add_annotation(x=trough["year_quarter"], y=trough[metric],
                    text=f"extreme: {trough['year_quarter']} ({trough[metric]:.1f})",
                    showarrow=True, arrowhead=1)
fig3.update_layout(height=400, margin=dict(l=20, r=20, t=50, b=20))
st.plotly_chart(fig3, width="stretch")

st.subheader("Elective recovery against 2019")
comp = elective.compare_years(quarterly).reset_index()
comp.columns = [str(c) for c in comp.columns]
st.dataframe(comp, width="stretch", hide_index=True)
st.caption("Per-country mean waits in 2019 and 2021 with the change.")
gap = elective.recovery_gap(quarterly, year=2024)
share = gap["recovered"].mean()
st.markdown(f"**{share:.1%} of regions recovered by 2024** "
            f"(2024 mean below 1.1× their 2019 baseline).")
st.dataframe(gap.sort_values("ratio", ascending=False).head(10),
             width="stretch", hide_index=True)
st.caption("Ten least-recovered regions by 2024-to-2019 ratio.")

footer()
