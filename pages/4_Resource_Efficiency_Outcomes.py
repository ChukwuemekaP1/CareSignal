"""Resource Efficiency & Outcomes: spend, flow and disease indicators."""

import plotly.express as px
import streamlit as st

from src import efficiency, equity
from src.ui import footer, get_data, hero, synthetic_banner

data = get_data()
quarterly = data["quarterly"]

hero("💰 Resource Efficiency & Outcomes", "What spending buys, where flow never moved, and slow disease drift.")
synthetic_banner()

st.subheader("Health spending per capita")
spend = efficiency.spend_yearly(quarterly).T
pick = st.multiselect("Countries", sorted(spend.columns.tolist()),
                      default=["United Kingdom", "Germany", "France", "Nigeria", "India"],
                      help="Yearly means from the analytical engine.")
plot = spend[pick] if pick else spend
fig = px.line(plot.reset_index(), x="year", y=plot.columns.tolist(),
              title="Spend per capita by year, USD (synthetic data)",
              labels={"year": "Year", "value": "USD"})
fig.update_layout(height=400, margin=dict(l=20, r=20, t=50, b=20))
st.plotly_chart(fig, width="stretch")

st.subheader("Patient flow: the measured null")
flow = efficiency.flow_by_phase(quarterly)
st.dataframe(flow, width="stretch")
st.caption("Length of stay and readmissions barely move across phases — a valid null finding.")
st.caption("Neither length of stay nor readmissions carries a recovery signal in this scenario, "
           "so neither feeds the radar.")

st.subheader("Spend vs outcomes (ecological, confounded)")
for outcome, label in [("elective_wait_weeks", "Elective waits"),
                       ("mortality_per_1000", "Crude mortality"),
                       ("readmission_30d_pct", "Readmissions")]:
    result = efficiency.spend_outcome_correlation(quarterly, outcome)
    st.markdown(f"**Spend vs {label}:** Pearson r = {result['pearson']:.2f} "
                f"(n = {result['n']} region means). Correlation only — income group and "
                f"population age confound every pairing here.")

st.subheader("Long-term disease indicators")
st.caption("Cardiovascular and cancer rates are crude (age-confounded); only diabetes is age-adjusted. "
           "Single-country groups equal one country.")
disease = st.selectbox("Indicator",
                       ["cardiovascular_prevalence_pct", "diabetes_prevalence_pct"],
                       format_func={"cardiovascular_prevalence_pct": "Cardiovascular %",
                                    "diabetes_prevalence_pct": "Diabetes %"}.get)
by_region = equity.gap_by_group(quarterly, disease, "who_region", period="year")
fig2 = px.line(by_region.drop(index="GAP (max-min)").T.reset_index(),
               x="year", y=by_region.index[:-1].tolist(),
               title=f"{disease} by WHO region and year (synthetic data)")
fig2.update_layout(height=400, margin=dict(l=20, r=20, t=50, b=20))
st.plotly_chart(fig2, width="stretch")

cancer = equity.gap_by_group(quarterly, "cancer_incidence_per_100k", "income_group", period="year")
fig3 = px.line(cancer.drop(index="GAP (max-min)").T.reset_index(),
               x="year", y=cancer.index[:-1].tolist(),
               title="Recorded cancer incidence by income group (synthetic data — 'recorded' reflects detection)")
fig3.update_layout(height=380, margin=dict(l=20, r=20, t=50, b=20))
st.plotly_chart(fig3, width="stretch")

footer()
