"""Resource efficiency and patient flow: spend, stays, readmissions."""

import pandas as pd


def spend_yearly(quarterly: pd.DataFrame,
                 countries: list[str] | None = None) -> pd.DataFrame:
    """Mean spend per capita per year, optionally for named countries only."""
    frame = quarterly
    if countries is not None:
        frame = quarterly[quarterly["country_name"].isin(countries)]
    return frame.groupby(["country_name", "year"])[
        "health_spend_per_capita_usd"].mean().unstack().round(0)


def flow_by_phase(quarterly: pd.DataFrame) -> pd.DataFrame:
    """Length of stay and readmissions per phase (null-check included).

    In the validated data both series are flat across phases; this function
    exists so the null is measured rather than assumed.
    """
    out = quarterly.groupby("pandemic_phase")[
        ["avg_length_of_stay_days", "readmission_30d_pct"]].mean().round(3)
    order = ["Pre-Pandemic", "Acute Pandemic", "Recovery", "Post-Pandemic"]
    return out.reindex(order)


def spend_outcome_correlation(quarterly: pd.DataFrame, outcome: str) -> dict:
    """Descriptive correlation of region-mean spend with a region-mean outcome.

    Ecological and heavily confounded (notably by income group and, for crude
    rates, by population age). Correlation only, never causation.
    """
    means = quarterly.groupby("system_id")[
        ["health_spend_per_capita_usd", outcome]].mean().dropna()
    return {
        "n": int(len(means)),
        "pearson": round(float(
            means["health_spend_per_capita_usd"].corr(means[outcome])), 3),
    }
