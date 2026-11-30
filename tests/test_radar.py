"""Boundary, missing-data and aggregation tests for the radar.

Hand-built fixtures only; no real data in this file.
"""

import math

import pandas as pd

from src.radar import (build_regional_ranking, flag_burnout, flag_ed,
                       flag_elective, flag_icu, flag_vacancy)
from src.thresholds import with_overrides


def test_icu_boundaries():
    assert flag_icu(85.1) == "red"
    assert flag_icu(85.0) == "amber"
    assert flag_icu(80.0) == "amber"
    assert flag_icu(79.9) == "green"


def test_ed_boundaries():
    assert flag_ed(69.9) == "red"
    assert flag_ed(70.0) == "amber"
    assert flag_ed(75.0) == "amber"
    assert flag_ed(75.1) == "green"


def test_vacancy_boundaries():
    assert flag_vacancy(10.1) == "red"
    assert flag_vacancy(10.0) == "amber"
    assert flag_vacancy(7.0) == "amber"
    assert flag_vacancy(6.9) == "green"


def test_burnout_boundaries():
    assert flag_burnout(70.1) == "red"
    assert flag_burnout(70.0) == "amber"
    assert flag_burnout(60.0) == "amber"
    assert flag_burnout(59.9) == "green"


def test_elective_ratio_boundaries():
    assert flag_elective(15.01, 10.0) == "red"
    assert flag_elective(15.0, 10.0) == "amber"
    assert flag_elective(11.0, 10.0) == "amber"
    assert flag_elective(10.9, 10.0) == "green"


def test_missing_inputs_are_unavailable_not_green():
    assert flag_icu(None) == "unavailable"
    assert flag_icu(float("nan")) == "unavailable"
    assert flag_ed(float("nan")) == "unavailable"
    assert flag_vacancy(None) == "unavailable"
    assert flag_burnout(float("nan")) == "unavailable"
    assert flag_elective(20.0, None) == "unavailable"
    assert flag_elective(20.0, float("nan")) == "unavailable"
    assert flag_elective(20.0, 0.0) == "unavailable"
    assert flag_elective(None, 10.0) == "unavailable"


def test_threshold_overrides_apply():
    strict = with_overrides(icu_red=80.0)
    assert flag_icu(81.0, strict) == "red"
    assert flag_icu(81.0) == "amber"


def _identity(system_id, code, name):
    return {"system_id": system_id, "system_code": code, "system_name": name,
            "country_name": "Testland", "iso3": "TST",
            "who_region": "Test Region", "income_group": "High income"}


def test_ranking_counts_and_sorts():
    quarterly = pd.DataFrame([
        # System 1: 2019 baseline of 10.0, then one red and one amber quarter.
        {**_identity(1, "TST-R01", "T1"), "year": 2019,
         "icu_occupancy_pct": 70.0, "ed_4hr_pct": 80.0, "elective_wait_weeks": 10.0},
        {**_identity(1, "TST-R01", "T1"), "year": 2020,
         "icu_occupancy_pct": 90.0, "ed_4hr_pct": 65.0, "elective_wait_weeks": 20.0},
        {**_identity(1, "TST-R01", "T1"), "year": 2020,
         "icu_occupancy_pct": 82.0, "ed_4hr_pct": 72.0, "elective_wait_weeks": 12.0},
        # System 2: calm everywhere.
        {**_identity(2, "TST-R02", "T2"), "year": 2019,
         "icu_occupancy_pct": 70.0, "ed_4hr_pct": 80.0, "elective_wait_weeks": 10.0},
        {**_identity(2, "TST-R02", "T2"), "year": 2020,
         "icu_occupancy_pct": 70.0, "ed_4hr_pct": 80.0, "elective_wait_weeks": 10.0},
    ])
    workforce = pd.DataFrame([
        {"system_id": 1, "survey_year": 2020,
         "vacancy_rate_pct": 12.0, "burnout_index": 65.0},
        {"system_id": 2, "survey_year": 2020,
         "vacancy_rate_pct": 5.0, "burnout_index": 55.0},
    ])
    ranking = build_regional_ranking(quarterly, workforce)
    assert list(ranking["system_id"]) == [1, 2]
    hot = ranking.iloc[0]
    assert hot["icu_red_quarters"] == 1
    assert hot["ed_red_quarters"] == 1
    assert hot["elective_red_quarters"] == 1  # 20.0 vs baseline 10.0
    assert hot["icu_amber_quarters"] == 1
    assert hot["vacancy_red_years"] == 1
    assert hot["burnout_amber_years"] == 1
    assert hot["red_flags"] == 4
    assert hot["amber_flags"] == 4
    assert hot["elective_baseline_available"]
    assert math.isclose(hot["elective_baseline_2019"], 10.0)
    calm = ranking.iloc[1]
    assert calm["red_flags"] == 0 and calm["amber_flags"] == 0


def test_ranking_reports_missing_baseline():
    quarterly = pd.DataFrame([
        {**_identity(1, "TST-R01", "T1"), "year": 2020,
         "icu_occupancy_pct": 70.0, "ed_4hr_pct": 80.0, "elective_wait_weeks": 99.0},
    ])
    workforce = pd.DataFrame([
        {"system_id": 1, "survey_year": 2020,
         "vacancy_rate_pct": 5.0, "burnout_index": 55.0},
    ])
    ranking = build_regional_ranking(quarterly, workforce)
    row = ranking.iloc[0]
    assert not row["elective_baseline_available"]
    assert row["elective_unavailable_quarters"] == 1
    assert row["elective_red_quarters"] == 0
