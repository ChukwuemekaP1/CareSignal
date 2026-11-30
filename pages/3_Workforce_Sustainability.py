"""Workforce Sustainability: vacancies, burnout and staffing."""

import pandas as pd
import plotly.express as px
import streamlit as st

from src import workforce
from src.ui import footer, get_data, hero, synthetic_banner

data = get_data()
staff = data["workforce"]

hero("🧑‍⚕️ Workforce Sustainability", "Headcount grew while availability shrank — annual survey grain throughout.")
synthetic_banner()
st.caption("One observation per region per survey year (Q4 fieldwork). Annual values are never expanded to quarters.")

st.subheader("Strain trends")
metric = st.selectbox("Metric", ["burnout_index", "vacancy_rate_pct"],
                      format_func={"burnout_index": "Burnout index", "vacancy_rate_pct": "Vacancy %"}.get)
trend = workforce.yearly_trend(staff, metric).reset_index()
peak = workforce.peak_year(staff, metric)
fig = px.line(trend, x="survey_year", y=metric, markers=True,
              title=f"Mean {metric} per survey year — peak {peak} (synthetic data)")
fig.update_layout(height=360, margin=dict(l=20, r=20, t=50, b=20))
st.plotly_chart(fig, width="stretch")

st.subheader("Vacancy vs burnout")
corr = workforce.vacancy_burnout_correlation(staff)
c1, c2, c3 = st.columns(3)
c1.metric("Pearson r", f"{corr['pearson']:.2f}")
c2.metric("Spearman ρ", f"{corr['spearman']:.2f}")
c3.metric("Survey rows", f"{corr['n']:,}")
fig2 = px.scatter(staff, x="vacancy_rate_pct", y="burnout_index", color="survey_year",
                  hover_data=["system_name", "country_name"],
                  title="Vacancy vs burnout per region-year (association, not causation)",
                  labels={"vacancy_rate_pct": "Vacancy %", "burnout_index": "Burnout"})
fig2.update_layout(height=440, margin=dict(l=20, r=20, t=50, b=20))
st.plotly_chart(fig2, width="stretch")

st.subheader("UK vs EU vs rest")
group = pd.Series(
    ["United Kingdom" if c == "United Kingdom" else ("EU" if e else "Rest")
     for c, e in zip(staff["country_name"], staff["is_eu_member"])],
    index=staff.index)
gtable = workforce.group_yearly(staff, group, metric)
fig3 = px.line(gtable.T.reset_index().melt(id_vars="survey_year"),
               x="survey_year", y="value", color="group", markers=True,
               title=f"Mean {metric} — UK vs EU vs rest (synthetic data)",
               labels={"survey_year": "Year", "value": metric, "group": "Group"})
fig3.update_layout(height=380, margin=dict(l=20, r=20, t=50, b=20))
st.plotly_chart(fig3, width="stretch")

st.subheader("Staffing availability")
for smetric, label in [("doctors_per_1000", "Doctors / 1,000"),
                       ("nurses_per_1000", "Nurses & midwives / 1,000")]:
    series = workforce.yearly_trend(staff, smetric)
    st.markdown(f"**{label}:** {series.loc[2018]:.2f} (2018) → "
                f"{series.loc[2024]:.2f} (2024) — headcount rose while vacancies rose faster.")

footer()
