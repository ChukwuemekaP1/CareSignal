"""Load the validated CareSignal datasets.

Primary source is the dtype-standardised parquet in ``data/processed/``. When a
parquet file is absent (fresh clone without generated artefacts), the loader
falls back to ``data/raw/*.csv`` with explicit dtypes and date parsing so the
result is identical in shape and meaning.
"""

from pathlib import Path

import pandas as pd

BASE_DIR = Path(__file__).resolve().parent.parent
RAW_DIR = BASE_DIR / "data" / "raw"
PROCESSED_DIR = BASE_DIR / "data" / "processed"

TABLES = ("country", "date", "health_system", "fact_health_performance", "workforce")
RAW_FILES = {
    "country": "country.csv",
    "date": "date.csv",
    "health_system": "health_system.csv",
    "fact_health_performance": "fact_health_performance.csv",
    "workforce": "workforce.csv",
}

_BOOL_COLUMNS = {
    "country": ("is_oecd_member", "is_eu_member"),
    "date": ("is_acute_pandemic",),
}


def _load_csv(name: str) -> pd.DataFrame:
    df = pd.read_csv(RAW_DIR / RAW_FILES[name], encoding="utf-8-sig")
    for column in _BOOL_COLUMNS.get(name, ()):
        df[column] = df[column].map({True: True, False: False, "TRUE": True, "FALSE": False})
    if name == "date":
        df["quarter_start_date"] = pd.to_datetime(df["quarter_start_date"])
        df["quarter_end_date"] = pd.to_datetime(df["quarter_end_date"])
    return df


def load_table(name: str) -> pd.DataFrame:
    """Load one validated table, preferring parquet with a CSV fallback."""
    if name not in TABLES:
        raise ValueError(f"Unknown table {name!r}; expected one of {TABLES}.")
    parquet = PROCESSED_DIR / f"{name}.parquet"
    if parquet.exists():
        return pd.read_parquet(parquet)
    csv_file = RAW_DIR / RAW_FILES[name]
    if not csv_file.exists():
        raise FileNotFoundError(
            f"Neither {parquet} nor {csv_file} exists. "
            "Place the five challenge CSVs in data/raw/."
        )
    return _load_csv(name)


def load_all() -> dict[str, pd.DataFrame]:
    """Load all five tables into a name-keyed dict."""
    return {name: load_table(name) for name in TABLES}
