"""Tests for core.cleaner across demo datasets, fixture sheets, strategies, and EN/TR logs."""

from __future__ import annotations

from pathlib import Path

import pandas as pd
import pytest

from core.cleaner import (
    MISSING_STRATEGIES,
    CleaningConfig,
    analyze_dataframe,
    clean_dataframe,
)
from core.demo_data import DEMO_DATASETS, load_demo_dataset
from core.loader import load_uploaded_file

FIXTURE_XLSX = Path(__file__).resolve().parent / "fixtures" / "messe_kahve_test.xlsx"


@pytest.mark.parametrize("demo_name", list(DEMO_DATASETS.keys()))
@pytest.mark.parametrize("lang", ["en", "tr"])
def test_clean_demo_datasets_all_strategies(demo_name: str, lang: str):
    raw_df, _ = load_demo_dataset(demo_name)
    raw_health = analyze_dataframe(raw_df)
    assert raw_health.row_count > 100
    assert raw_health.duplicate_rows > 0

    for strategy in MISSING_STRATEGIES:
        cfg = CleaningConfig(
            trim_whitespace=True,
            remove_duplicates=True,
            auto_parse_types=True,
            missing_strategy=strategy,
        )
        cleaned, log = clean_dataframe(raw_df, cfg, lang=lang)
        assert len(log) >= 1
        assert cleaned.duplicated().sum() == 0
        assert all(str(c) == str(c).strip() for c in cleaned.columns)

        if strategy == "Drop rows":
            assert cleaned.isna().sum().sum() == 0


def test_clean_fixture_sheets_no_crash():
    raw = FIXTURE_XLSX.read_bytes()
    for sheet in ("Kahve makineleri", "Sarf ve Messe hizmetleri"):
        ds = load_uploaded_file(raw, FIXTURE_XLSX.name, sheet_name=sheet)
        for lang in ("en", "tr"):
            cleaned, log = clean_dataframe(ds.df, CleaningConfig(), lang=lang)
            assert cleaned.shape[0] == ds.df.shape[0]
            assert isinstance(log, list)
            assert len(log) >= 1


def test_whitespace_duplicates_comma_decimals_and_mixed_dates():
    df = pd.DataFrame(
        {
            " Name ": ["  Alice ", "Bob  ", "  Alice "],
            "Score": ["12,5", "18,75", "12,5"],
            "When": ["2025-03-01", "02/03/2025", "2025-03-01"],
        }
    )
    cleaned_en, log_en = clean_dataframe(df, CleaningConfig(), lang="en")
    cleaned_tr, log_tr = clean_dataframe(df, CleaningConfig(), lang="tr")

    assert list(cleaned_en.columns) == ["Name", "Score", "When"]
    assert len(cleaned_en) == 2
    assert cleaned_en["Name"].tolist() == ["Alice", "Bob"]
    assert pd.api.types.is_numeric_dtype(cleaned_en["Score"])
    assert pytest.approx(cleaned_en["Score"].tolist()) == [12.5, 18.75]
    assert pd.api.types.is_datetime64_any_dtype(cleaned_en["When"])

    assert cleaned_en.equals(cleaned_tr)
    assert log_en != log_tr
