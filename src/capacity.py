"""Acute capacity stress: ICU occupancy and ED performance."""

import pandas as pd

PHASE_ORDER = ["Pre-Pandemic", "Acute Pandemic", "Recovery", "Post-Pandemic"]


def by_phase(quarterly: pd.DataFrame, metric: str) -> pd.DataFrame:
    """Mean, median and quartiles of ``metric`` per pandemic phase."""
    grouped = quarterly.groupby("pandemic_phase")[metric]
    out = grouped.agg(["count", "mean", "median", "min", "max"]).round(3)
    out["p25"] = grouped.quantile(0.25).round(3)
    out["p75"] = grouped.quantile(0.75).round(3)
    return out.reindex(PHASE_ORDER)


def pre_acute_delta_by_country(
    quarterly: pd.DataFrame, metric: str = "icu_occupancy_pct"
) -> pd.DataFrame:
    """Per-country phase means plus the acute-minus-pre change."""
    means = quarterly.groupby(["country_name", "pandemic_phase"])[metric].mean().unstack()
    means["delta"] = means["Acute Pandemic"] - means["Pre-Pandemic"]
    return means.round(3).sort_values("delta", ascending=False)


def quarterly_trend(quarterly: pd.DataFrame, metric: str) -> pd.DataFrame:
    """Mean ``metric`` per quarter in calendar order."""
    trend = quarterly.groupby(["date_id", "year_quarter"])[metric].mean().reset_index()
    return trend.sort_values("date_id").round(3)


def worst_quarter(trend: pd.DataFrame, metric: str, worst: str = "min") -> pd.Series:
    """Quarter row with the minimum (ED-like) or maximum (ICU-like) value."""
    if worst == "min":
        return trend.loc[trend[metric].idxmin()]
    return trend.loc[trend[metric].idxmax()]
