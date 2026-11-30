"""Loader tests: parquet-first, CSV fallback, and clear missing-data errors."""

import pandas as pd
import pytest

from src import data_loader as dl


def test_load_all_returns_five_tables_with_expected_shapes():
    tables = dl.load_all()
    assert set(tables) == set(dl.TABLES)
    assert len(tables["country"]) == 32
    assert len(tables["date"]) == 28
    assert len(tables["health_system"]) == 212
    assert len(tables["fact_health_performance"]) == 5936
    assert len(tables["workforce"]) == 1484


def test_csv_fallback_matches_parquet_shape_and_columns(tmp_path, monkeypatch):
    monkeypatch.setattr(dl, "PROCESSED_DIR", tmp_path / "empty")
    frame = dl.load_table("country")
    assert len(frame) == 32
    assert frame["is_eu_member"].dtype == bool
    assert frame["is_oecd_member"].dtype == bool


def test_csv_fallback_parses_quarter_dates(tmp_path, monkeypatch):
    monkeypatch.setattr(dl, "PROCESSED_DIR", tmp_path / "empty")
    frame = dl.load_table("date")
    assert pd.api.types.is_datetime64_any_dtype(frame["quarter_start_date"])
    assert bool((frame["quarter_start_date"] < frame["quarter_end_date"]).all())


def test_missing_everywhere_raises_helpful_error(tmp_path, monkeypatch):
    monkeypatch.setattr(dl, "PROCESSED_DIR", tmp_path / "empty")
    monkeypatch.setattr(dl, "RAW_DIR", tmp_path / "also-empty")
    with pytest.raises(FileNotFoundError, match="data/raw"):
        dl.load_table("country")


def test_unknown_table_rejected():
    with pytest.raises(ValueError, match="Unknown table"):
        dl.load_table("beds")
