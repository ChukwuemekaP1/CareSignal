"""Regional Pressure Radar: transparent screening flags.

Every flag is one value, one named column and one visible cutoff. Flags are
"red", "amber", "green" or "unavailable" (missing input, or a missing/zero
elective baseline). Red and amber counts are always reported separately; the
ranking sorts by red count then amber count. There is no weighted score and no
hidden composite anywhere in this module.
"""

import numpy as np
import pandas as pd

from .panel import elective_baseline_2019
from .thresholds import DEFAULT_THRESHOLDS, Thresholds

RED = "red"
AMBER = "amber"
GREEN = "green"
UNAVAILABLE = "unavailable"


def _is_missing(value) -> bool:
    return value is None or (isinstance(value, float) and np.isnan(value)) or pd.isna(value)


def flag_icu(value, thresholds: Thresholds = DEFAULT_THRESHOLDS) -> str:
    if _is_missing(value):
        return UNAVAILABLE
    if value > thresholds.icu_red:
        return RED
    if value >= thresholds.icu_amber_low:
        return AMBER
    return GREEN


def flag_ed(value, thresholds: Thresholds = DEFAULT_THRESHOLDS) -> str:
    if _is_missing(value):
        return UNAVAILABLE
    if value < thresholds.ed_red:
        return RED
    if value <= thresholds.ed_amber_high:
        return AMBER
    return GREEN


def flag_vacancy(value, thresholds: Thresholds = DEFAULT_THRESHOLDS) -> str:
    if _is_missing(value):
        return UNAVAILABLE
    if value > thresholds.vacancy_red:
        return RED
    if value >= thresholds.vacancy_amber_low:
        return AMBER
    return GREEN


def flag_burnout(value, thresholds: Thresholds = DEFAULT_THRESHOLDS) -> str:
    if _is_missing(value):
        return UNAVAILABLE
    if value > thresholds.burnout_red:
        return RED
    if value >= thresholds.burnout_amber_low:
        return AMBER
    return GREEN


def flag_elective(value, baseline, thresholds: Thresholds = DEFAULT_THRESHOLDS) -> str:
    if _is_missing(value) or _is_missing(baseline) or baseline <= 0:
        return UNAVAILABLE
    ratio = value / baseline
    if ratio > thresholds.elective_red_ratio:
        return RED
    if ratio >= thresholds.elective_amber_low_ratio:
        return AMBER
    return GREEN


def _count(flags: pd.Series, level: str) -> pd.Series:
    return (flags == level).groupby(level=0).sum()


def build_regional_ranking(
    quarterly: pd.DataFrame,
    workforce: pd.DataFrame,
    thresholds: Thresholds = DEFAULT_THRESHOLDS,
) -> pd.DataFrame:
    """One row per region with separate red and amber counts.

    Clinical fronts count quarters (of up to 28); workforce fronts count
    survey years (of up to 7). Annual workforce rows are never expanded to
    quarterly grain. ``red_flags`` and ``amber_flags`` are plain within-colour
    sums used only for sorting; they are never combined into one number.
    """
    clinical = quarterly.copy()
    clinical["icu_flag"] = clinical["icu_occupancy_pct"].map(lambda v: flag_icu(v, thresholds))
    clinical["ed_flag"] = clinical["ed_4hr_pct"].map(lambda v: flag_ed(v, thresholds))
    baseline = elective_baseline_2019(quarterly)
    clinical["elective_baseline"] = clinical["system_id"].map(baseline)
    clinical["elective_flag"] = [
        flag_elective(v, b, thresholds)
        for v, b in zip(clinical["elective_wait_weeks"], clinical["elective_baseline"])
    ]

    staff = workforce.copy()
    staff["vacancy_flag"] = staff["vacancy_rate_pct"].map(lambda v: flag_vacancy(v, thresholds))
    staff["burnout_flag"] = staff["burnout_index"].map(lambda v: flag_burnout(v, thresholds))

    by_system = clinical.groupby("system_id")
    by_staff = staff.groupby("system_id")
    ranking = pd.DataFrame({
        "icu_red_quarters": by_system["icu_flag"].apply(lambda s: int((s == RED).sum())),
        "icu_amber_quarters": by_system["icu_flag"].apply(lambda s: int((s == AMBER).sum())),
        "ed_red_quarters": by_system["ed_flag"].apply(lambda s: int((s == RED).sum())),
        "ed_amber_quarters": by_system["ed_flag"].apply(lambda s: int((s == AMBER).sum())),
        "elective_red_quarters": by_system["elective_flag"].apply(lambda s: int((s == RED).sum())),
        "elective_amber_quarters": by_system["elective_flag"].apply(lambda s: int((s == AMBER).sum())),
        "elective_unavailable_quarters": by_system["elective_flag"].apply(
            lambda s: int((s == UNAVAILABLE).sum())),
    })
    ranking["vacancy_red_years"] = by_staff["vacancy_flag"].apply(lambda s: int((s == RED).sum()))
    ranking["vacancy_amber_years"] = by_staff["vacancy_flag"].apply(lambda s: int((s == AMBER).sum()))
    ranking["burnout_red_years"] = by_staff["burnout_flag"].apply(lambda s: int((s == RED).sum()))
    ranking["burnout_amber_years"] = by_staff["burnout_flag"].apply(lambda s: int((s == AMBER).sum()))
    ranking["unavailable_cells"] = (
        by_system["icu_flag"].apply(lambda s: int((s == UNAVAILABLE).sum()))
        + by_system["ed_flag"].apply(lambda s: int((s == UNAVAILABLE).sum()))
        + ranking["elective_unavailable_quarters"]
        + by_staff["vacancy_flag"].apply(lambda s: int((s == UNAVAILABLE).sum()))
        + by_staff["burnout_flag"].apply(lambda s: int((s == UNAVAILABLE).sum()))
    )
    ranking["red_flags"] = (
        ranking["icu_red_quarters"] + ranking["ed_red_quarters"]
        + ranking["elective_red_quarters"] + ranking["vacancy_red_years"]
        + ranking["burnout_red_years"]
    )
    ranking["amber_flags"] = (
        ranking["icu_amber_quarters"] + ranking["ed_amber_quarters"]
        + ranking["elective_amber_quarters"] + ranking["vacancy_amber_years"]
        + ranking["burnout_amber_years"]
    )

    identity = (
        quarterly.groupby("system_id")
        .first()[["system_code", "system_name", "country_name", "iso3",
                  "who_region", "income_group"]]
    )
    ranking = ranking.join(identity)
    ranking["elective_baseline_2019"] = baseline
    ranking["elective_baseline_available"] = ranking["elective_baseline_2019"].notna()
    ranking = ranking.reset_index()
    columns = ["system_id", "system_code", "system_name", "country_name", "iso3",
               "who_region", "income_group", "icu_red_quarters",
               "icu_amber_quarters", "ed_red_quarters", "ed_amber_quarters",
               "elective_red_quarters", "elective_amber_quarters",
               "elective_baseline_2019", "elective_baseline_available",
               "elective_unavailable_quarters", "vacancy_red_years",
               "vacancy_amber_years", "burnout_red_years",
               "burnout_amber_years", "unavailable_cells", "red_flags",
               "amber_flags"]
    return ranking[columns].sort_values(
        ["red_flags", "amber_flags", "system_id"],
        ascending=[False, False, True],
    ).reset_index(drop=True)
