"""Workforce sustainability: vacancies, staffing and burnout.

All functions keep the annual survey grain: one row per region per survey
year. Nothing here expands annual observations to quarterly frequency.
"""

import pandas as pd


def yearly_trend(workforce: pd.DataFrame, metric: str) -> pd.Series:
    """Mean ``metric`` per survey year."""
    return workforce.groupby("survey_year")[metric].mean().round(3)


def peak_year(workforce: pd.DataFrame, metric: str) -> int:
    """Survey year with the highest mean ``metric``."""
    return int(yearly_trend(workforce, metric).idxmax())


def vacancy_burnout_correlation(workforce: pd.DataFrame) -> dict:
    """Descriptive linear association between vacancies and burnout.

    Correlation only; it says nothing about causation.
    """
    clean = workforce[["vacancy_rate_pct", "burnout_index"]].dropna()
    return {
        "n": int(len(clean)),
        "pearson": round(float(clean["vacancy_rate_pct"].corr(clean["burnout_index"])), 3),
        "spearman": round(float(clean["vacancy_rate_pct"].corr(
            clean["burnout_index"], method="spearman")), 3),
    }


def group_yearly(workforce: pd.DataFrame, group: pd.Series,
                 metric: str) -> pd.DataFrame:
    """Mean ``metric`` per survey year per caller-supplied group label."""
    frame = workforce.assign(group=group.values)
    return frame.groupby(["group", "survey_year"])[metric].mean().unstack().round(3)
