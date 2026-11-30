"""Panel-grain and baseline tests on hand-built fixtures."""

import pandas as pd

from src.panel import elective_baseline_2019, quarterly_panel


def _tables():
    country = pd.DataFrame({
        "country_id": [1], "country_name": ["Testland"], "iso3": ["TST"],
        "who_region": ["Test Region"], "income_group": ["High income"]})
    date = pd.DataFrame({
        "date_id": [1, 2], "year": [2019, 2020],
        "year_quarter": ["2019 Q1", "2020 Q1"],
        "pandemic_phase": ["Pre-Pandemic", "Pre-Pandemic"]})
    system = pd.DataFrame({
        "system_id": [1, 2], "country_id": [1, 1],
        "system_code": ["TST-R01", "TST-R02"],
        "system_name": ["T1", "T2"], "area_type": ["Urban", "Rural"]})
    perf = pd.DataFrame({
        "perf_id": [1, 2, 3], "system_id": [1, 1, 2],
        "country_id": [1, 1, 1], "date_id": [1, 2, 2],
        "elective_wait_weeks": [8.0, 12.0, 9.0]})
    return {"country": country, "date": date, "health_system": system,
            "fact_health_performance": perf}


def test_quarterly_panel_keeps_one_row_per_region_quarter():
    panel = quarterly_panel(_tables())
    assert len(panel) == 3
    assert set(panel["system_name"]) == {"T1", "T2"}
    assert set(panel["country_name"]) == {"Testland"}


def test_baseline_uses_2019_only_and_skips_uncovered_regions():
    baseline = elective_baseline_2019(quarterly_panel(_tables()))
    assert baseline.to_dict() == {1: 8.0}
    assert 2 not in baseline.index  # no 2019 row: unavailable, never zero
