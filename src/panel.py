"""Analysis-ready panels with correct aggregation grain.

Quarterly performance rows join to date, country and region attributes. The
annual workforce survey is never expanded to quarterly grain: it stays one row
per region per survey year and joins other workforce analysis on
``(system_id, survey_year)``. The 2019 elective baseline is one value per
region (mean of its four 2019 quarters); regions without 2019 cover carry NaN
and their elective flags report "unavailable".
"""

import pandas as pd

BASELINE_YEAR = 2019


def quarterly_panel(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    """One row per region per quarter with date, country and region columns."""
    panel = tables["fact_health_performance"].merge(
        tables["date"], on="date_id", how="left", validate="many_to_one"
    )
    panel = panel.merge(
        tables["country"], on="country_id", how="left", validate="many_to_one"
    )
    panel = panel.merge(
        tables["health_system"],
        on=["system_id", "country_id"],
        how="left",
        validate="many_to_one",
    )
    return panel


def workforce_panel(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    """One row per region per survey year with country and region columns."""
    panel = tables["workforce"].merge(
        tables["country"], on="country_id", how="left", validate="many_to_one"
    )
    panel = panel.merge(
        tables["health_system"][["system_id", "country_id", "system_code",
                                 "system_name", "area_type"]],
        on=["system_id", "country_id"],
        how="left",
        validate="many_to_one",
    )
    return panel


def elective_baseline_2019(quarterly: pd.DataFrame) -> pd.Series:
    """Mean 2019 elective waits per region, indexed by ``system_id``.

    Regions with no 2019 quarters are absent from the result; callers must
    treat their elective flags as unavailable, never as green.
    """
    year_2019 = quarterly.loc[quarterly["year"] == BASELINE_YEAR]
    return year_2019.groupby("system_id")["elective_wait_weeks"].mean()
