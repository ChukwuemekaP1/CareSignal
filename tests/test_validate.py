"""Integrity-check tests on hand-built fixtures."""

import pandas as pd

from src.validate import (check_foreign_keys, check_missing,
                          check_primary_keys, check_ranges,
                          check_row_counts)


def _clean_tables():
    country = pd.DataFrame({"country_id": [1, 2]})
    date = pd.DataFrame({"date_id": [1]})
    system = pd.DataFrame({"system_id": [1], "country_id": [1],
                           "population_thousands": [100],
                           "hospitals_count": [5]})
    perf = pd.DataFrame({
        "perf_id": [1], "system_id": [1], "country_id": [1], "date_id": [1],
        "icu_occupancy_pct": [75.0], "ed_4hr_pct": [80.0],
        "elective_wait_weeks": [9.0], "beds_per_1000": [3.0],
        "mortality_per_1000": [8.0], "readmission_30d_pct": [13.0],
        "avg_length_of_stay_days": [6.0],
        "cardiovascular_prevalence_pct": [9.0],
        "diabetes_prevalence_pct": [6.0],
        "cancer_incidence_per_100k": [500.0],
        "respiratory_illness_pct": [9.0],
        "health_spend_per_capita_usd": [4000],
    })
    workforce = pd.DataFrame({
        "workforce_id": [1], "system_id": [1], "country_id": [1],
        "date_id": [1], "doctors_per_1000": [3.0], "nurses_per_1000": [8.0],
        "vacancy_rate_pct": [7.0], "burnout_index": [60.0],
        "international_recruit_pct": [15.0],
    })
    return {"country": country, "date": date, "health_system": system,
            "fact_health_performance": perf, "workforce": workforce}


def test_clean_fixture_passes_key_fk_range_and_missing_checks():
    tables = _clean_tables()
    assert check_missing(tables) == []
    assert check_primary_keys(tables) == []
    assert check_foreign_keys(tables) == []
    assert check_ranges(tables) == []


def test_row_counts_flag_wrong_sizes():
    issues = check_row_counts(_clean_tables())
    assert len(issues) == 5  # every table differs from production counts


def test_duplicate_key_detected():
    tables = _clean_tables()
    tables["country"] = pd.DataFrame({"country_id": [1, 1]})
    issues = check_primary_keys(tables)
    assert len(issues) == 1 and "country_id" in issues[0]


def test_orphan_foreign_key_detected():
    tables = _clean_tables()
    tables["fact_health_performance"] = tables["fact_health_performance"].assign(
        system_id=[999])
    issues = check_foreign_keys(tables)
    assert len(issues) == 1 and "999" not in issues[0] and "system_id" in issues[0]


def test_range_violation_detected():
    tables = _clean_tables()
    tables["fact_health_performance"] = tables["fact_health_performance"].assign(
        icu_occupancy_pct=[101.0])
    issues = check_ranges(tables)
    assert len(issues) == 1 and "icu_occupancy_pct" in issues[0]


def test_missing_value_detected():
    tables = _clean_tables()
    tables["workforce"] = tables["workforce"].assign(burnout_index=[None])
    issues = check_missing(tables)
    assert len(issues) == 1 and "burnout_index" in issues[0]
