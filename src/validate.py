"""Data-integrity checks for the CareSignal tables.

Each check returns a list of human-readable issue strings; an empty list means
the check passed. :func:`validate_all` runs every check and returns the issues
grouped by check name.
"""

import pandas as pd

EXPECTED_ROWS = {
    "country": 32,
    "date": 28,
    "health_system": 212,
    "fact_health_performance": 5936,
    "workforce": 1484,
}

PRIMARY_KEYS = {
    "country": "country_id",
    "date": "date_id",
    "health_system": "system_id",
    "fact_health_performance": "perf_id",
    "workforce": "workforce_id",
}

FOREIGN_KEYS = [
    ("fact_health_performance", "system_id", "health_system", "system_id"),
    ("fact_health_performance", "country_id", "country", "country_id"),
    ("fact_health_performance", "date_id", "date", "date_id"),
    ("workforce", "system_id", "health_system", "system_id"),
    ("workforce", "country_id", "country", "country_id"),
    ("workforce", "date_id", "date", "date_id"),
    ("health_system", "country_id", "country", "country_id"),
]

BOUNDED_COLUMNS = {
    "fact_health_performance": {
        "icu_occupancy_pct": (0, 100),
        "ed_4hr_pct": (0, 100),
        "elective_wait_weeks": (0, None),
        "beds_per_1000": (0, None),
        "mortality_per_1000": (0, None),
        "readmission_30d_pct": (0, 100),
        "avg_length_of_stay_days": (0, None),
        "cardiovascular_prevalence_pct": (0, 100),
        "diabetes_prevalence_pct": (0, 100),
        "cancer_incidence_per_100k": (0, None),
        "respiratory_illness_pct": (0, 100),
        "health_spend_per_capita_usd": (0, None),
    },
    "workforce": {
        "doctors_per_1000": (0, None),
        "nurses_per_1000": (0, None),
        "vacancy_rate_pct": (0, 100),
        "burnout_index": (0, 100),
        "international_recruit_pct": (0, 100),
    },
    "health_system": {
        "population_thousands": (0, None),
        "hospitals_count": (0, None),
    },
}


def check_row_counts(tables: dict[str, pd.DataFrame]) -> list[str]:
    issues = []
    for name, expected in EXPECTED_ROWS.items():
        actual = len(tables[name])
        if actual != expected:
            issues.append(f"{name}: {actual} rows, expected {expected}.")
    return issues


def check_missing(tables: dict[str, pd.DataFrame]) -> list[str]:
    issues = []
    for name, df in tables.items():
        missing = df.isna().sum()
        for column, count in missing[missing > 0].items():
            issues.append(f"{name}.{column}: {count} missing value(s).")
    return issues


def check_primary_keys(tables: dict[str, pd.DataFrame]) -> list[str]:
    issues = []
    for name, key in PRIMARY_KEYS.items():
        duplicated = int(tables[name].duplicated(subset=[key]).sum())
        if duplicated:
            issues.append(f"{name}.{key}: {duplicated} duplicate key value(s).")
    return issues


def check_foreign_keys(tables: dict[str, pd.DataFrame]) -> list[str]:
    issues = []
    for child, column, parent, parent_column in FOREIGN_KEYS:
        orphans = int(
            (~tables[child][column].isin(set(tables[parent][parent_column]))).sum()
        )
        if orphans:
            issues.append(
                f"{child}.{column}: {orphans} value(s) missing from "
                f"{parent}.{parent_column}."
            )
    return issues


def check_ranges(tables: dict[str, pd.DataFrame]) -> list[str]:
    issues = []
    for name, columns in BOUNDED_COLUMNS.items():
        for column, (low, high) in columns.items():
            series = tables[name][column]
            bad = pd.Series(False, index=series.index)
            if low is not None:
                bad = bad | (series < low)
            if high is not None:
                bad = bad | (series > high)
            count = int(bad.sum())
            if count:
                issues.append(f"{name}.{column}: {count} out-of-range value(s).")
    return issues


def validate_all(tables: dict[str, pd.DataFrame]) -> dict[str, list[str]]:
    """Run every integrity check; empty lists mean a clean bill of health."""
    return {
        "row_counts": check_row_counts(tables),
        "missing": check_missing(tables),
        "primary_keys": check_primary_keys(tables),
        "foreign_keys": check_foreign_keys(tables),
        "ranges": check_ranges(tables),
    }
