"""Regional Pressure Radar: ranked regions, indicators and drill-down."""

import pandas as pd
import plotly.express as px
import streamlit as st

from src import radar
from src.ui import footer, get_data, hero, kpi_card, pill, synthetic_banner

data = get_data()
quarterly, staff, ranking = data["quarterly"], data["workforce"], data["ranking"]
thresholds = data["thresholds"]

hero("📡 Regional Pressure Radar",
     "Regions with overlapping operational pressure — every flag traces to one value and one cutoff.")
synthetic_banner()

with st.expander("How to read this radar", expanded=False):
    st.markdown(
        "Clinical fronts (ICU, ED, elective) count **quarters** of up to 28 per region; "
        "workforce fronts (vacancy, burnout) count **survey years** of up to 7. "
        "Red and amber are separate counts, sorted red-first. Thresholds are scenario "
        "screening values, not clinical standards — see Evidence & Methodology.")

cols = st.columns(3)
with cols[0]:
    kpi_card("Red cells", f"{int(ranking['red_flags'].sum()):,}",
             "region-quarters / region-years")
with cols[1]:
    kpi_card("Amber cells", f"{int(ranking['amber_flags'].sum()):,}",
             "region-quarters / region-years")
with cols[2]:
    kpi_card("Regions with any red", f"{int((ranking['red_flags'] > 0).sum())} / 212",
             "of all regions")

st.subheader("Ranked regions")
f1, f2, f3 = st.columns(3)
with f1:
    regions = st.multiselect("WHO region", sorted(ranking["who_region"].unique()),
                             help="Filter the ranking to these WHO regions.")
with f2:
    incomes = st.multiselect("Income group", sorted(ranking["income_group"].unique()),
                             help="Filter the ranking to these income groups.")
with f3:
    min_red = st.slider("Minimum red flags", 0, int(ranking["red_flags"].max()), 0,
                        help="Show only regions with at least this many red flags.")
view = ranking.copy()
if regions:
    view = view[view["who_region"].isin(regions)]
if incomes:
    view = view[view["income_group"].isin(incomes)]
view = view[view["red_flags"] >= min_red]
st.dataframe(
    view[["system_name", "country_name", "who_region", "icu_red_quarters",
          "ed_red_quarters", "elective_red_quarters", "vacancy_red_years",
          "burnout_red_years", "red_flags", "amber_flags"]],
    width="stretch", hide_index=True,
    column_config={
        "system_name": st.column_config.TextColumn("Region"),
        "country_name": st.column_config.TextColumn("Country"),
        "red_flags": st.column_config.NumberColumn("Red", format="%d"),
        "amber_flags": st.column_config.NumberColumn("Amber", format="%d"),
    },
)
st.caption(f"Showing {len(view)} of 212 regions.")
if len(view) == 0:
    st.warning("No regions match these filters. Loosen the filters to continue.")
    footer()
    st.stop()

st.subheader("Regional drill-down")
choice = st.selectbox("Region", view["system_name"].tolist() or ranking["system_name"].tolist(),
                      help="Inspect one region's flags, latest status and trends.")
row = ranking.loc[ranking["system_name"] == choice].iloc[0]
system_id = int(row["system_id"])
st.markdown(f"**{row['system_name']}** · {row['country_name']} · {row['who_region']} · "
            f"{row['income_group']} · red **{int(row['red_flags'])}** / amber **{int(row['amber_flags'])}**")

latest_q = quarterly[(quarterly["system_id"] == system_id)
                     & (quarterly["date_id"] == quarterly["date_id"].max())].iloc[0]
latest_w = staff[(staff["system_id"] == system_id)
                 & (staff["survey_year"] == staff["survey_year"].max())]
icu_flag = radar.flag_icu(latest_q["icu_occupancy_pct"], thresholds)
ed_flag = radar.flag_ed(latest_q["ed_4hr_pct"], thresholds)
el_flag = radar.flag_elective(latest_q["elective_wait_weeks"],
                              row["elective_baseline_2019"], thresholds)
st.markdown("Latest quarter (2024 Q4): "
            f"ICU {pill(icu_flag, f'{icu_flag} {latest_q["icu_occupancy_pct"]:.1f}%')} "
            f"ED {pill(ed_flag, f'{ed_flag} {latest_q["ed_4hr_pct"]:.1f}%')} "
            f"Elective {pill(el_flag, f'{el_flag} {latest_q["elective_wait_weeks"]:.1f} wks')} ",
            unsafe_allow_html=True)
if len(latest_w):
    latest_w = latest_w.iloc[0]
    vac_flag = radar.flag_vacancy(latest_w["vacancy_rate_pct"], thresholds)
    bur_flag = radar.flag_burnout(latest_w["burnout_index"], thresholds)
    st.markdown("Latest survey (2024): "
                f"Vacancy {pill(vac_flag, f'{vac_flag} {latest_w["vacancy_rate_pct"]:.1f}%')} "
                f"Burnout {pill(bur_flag, f'{bur_flag} {latest_w["burnout_index"]:.1f}')} ",
                unsafe_allow_html=True)

metric = st.selectbox("Drill-down metric", ["icu_occupancy_pct", "ed_4hr_pct", "elective_wait_weeks"],
                      format_func={"icu_occupancy_pct": "ICU %", "ed_4hr_pct": "ED 4-hour %",
                                   "elective_wait_weeks": "Elective wks"}.get)
series = quarterly[quarterly["system_id"] == system_id].sort_values("date_id")
fig = px.line(series, x="year_quarter", y=metric, markers=True,
              title=f"{choice} — {metric} by quarter (synthetic data)")
if metric == "icu_occupancy_pct":
    fig.add_hline(y=thresholds.icu_red, line_color="red",
                  annotation_text="red > 85")
    fig.add_hline(y=thresholds.icu_amber_low, line_color="orange",
                  annotation_text="amber ≥ 80")
elif metric == "ed_4hr_pct":
    fig.add_hline(y=thresholds.ed_red, line_color="red", annotation_text="red < 70")
    fig.add_hline(y=thresholds.ed_amber_high, line_color="orange",
                  annotation_text="amber ≤ 75")
else:
    base = row["elective_baseline_2019"]
    if pd.notna(base):
        fig.add_hline(y=base * thresholds.elective_red_ratio, line_color="red",
                      annotation_text=f"red > 1.5× baseline ({base:.1f} wks)")
        fig.add_hline(y=base * thresholds.elective_amber_low_ratio, line_color="orange",
                      annotation_text="amber ≥ 1.1× baseline")
fig.update_layout(xaxis_title="Quarter", height=400,
                  margin=dict(l=20, r=20, t=50, b=20))
st.plotly_chart(fig, width="stretch")

flags = pd.DataFrame({
    "quarter": series["year_quarter"],
    "icu": series["icu_occupancy_pct"].map(lambda v: radar.flag_icu(v, thresholds)),
    "ed": series["ed_4hr_pct"].map(lambda v: radar.flag_ed(v, thresholds)),
    "elective": [radar.flag_elective(v, row["elective_baseline_2019"], thresholds)
                 for v in series["elective_wait_weeks"]],
})
red_only = flags[(flags[["icu", "ed", "elective"]] == "red").any(axis=1)]
st.markdown(f"**Red quarters for {choice}: {len(red_only)} of 28**")
if len(red_only):
    st.dataframe(red_only, width="stretch", hide_index=True)

footer()
