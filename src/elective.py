"""Elective backlog and recovery against the 2019 baseline."""

import pandas as pd

from .panel import elective_baseline_2019
from .thresholds import DEFAULT_THRESHOLDS, Thresholds


def compare_years(quarterly: pd.DataFrame, first: int = 2019,
                  second: int = 2021) -> pd.DataFrame:
    """Per-country yearly means for two years plus the change."""
    means = quarterly[quarterly["year"].isin([first, second])].groupby(
        ["country_name", "year"])["elective_wait_weeks"].mean().unstack()
    means["delta"] = means[second] - means[first]
    return means.round(3).sort_values("delta", ascending=False)


def recovery_gap(quarterly: pd.DataFrame, year: int = 2024,
                 thresholds: Thresholds = DEFAULT_THRESHOLDS) -> pd.DataFrame:
    """Per-region baseline, current-year mean, ratio and recovered flag.

    A region counts as recovered when its ``year`` mean sits below the amber
    band (ratio under 1.1× baseline). Regions without a baseline carry NaN
    and ``recovered`` stays False with ``baseline_available`` False.
    """
    baseline = elective_baseline_2019(quarterly)
    current = quarterly.loc[quarterly["year"] == year].groupby("system_id")[
        "elective_wait_weeks"].mean()
    gap = pd.DataFrame({"baseline_2019": baseline, f"mean_{year}": current})
    gap["ratio"] = gap[f"mean_{year}"] / gap["baseline_2019"]
    gap["baseline_available"] = gap["baseline_2019"].notna() & (gap["baseline_2019"] > 0)
    gap["recovered"] = gap["baseline_available"] & (
        gap["ratio"] < thresholds.elective_amber_low_ratio)
    identity = quarterly.groupby("system_id").first()[["system_name", "country_name"]]
    return gap.join(identity).reset_index().round(3)


def yearly_trend(quarterly: pd.DataFrame,
                 countries: list[str] | None = None) -> pd.DataFrame:
    """Mean elective waits per year, optionally for named countries only."""
    frame = quarterly
    if countries is not None:
        frame = quarterly[quarterly["country_name"].isin(countries)]
    return frame.groupby(["country_name", "year"])["elective_wait_weeks"].mean(
        ).unstack().round(3)
