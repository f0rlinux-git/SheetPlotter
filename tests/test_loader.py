"""Tests for core.loader (Excel hyperlinks, Turkish chars, CSV encodings/delimiters, errors)."""

from __future__ import annotations

from pathlib import Path

import pandas as pd
import pytest

from core.loader import get_excel_sheet_names, load_uploaded_file

FIXTURE_XLSX = Path(__file__).resolve().parent / "fixtures" / "messe_kahve_test.xlsx"


def test_fixture_sheet_names():
    raw = FIXTURE_XLSX.read_bytes()
    sheets = get_excel_sheet_names(raw, FIXTURE_XLSX.name)
    assert sheets == ["Kahve makineleri", "Sarf ve Messe hizmetleri"]


def test_load_sheet1_kahve_makineleri():
    raw = FIXTURE_XLSX.read_bytes()
    ds = load_uploaded_file(raw, FIXTURE_XLSX.name, sheet_name="Kahve makineleri")
    assert ds.file_type == "Excel"
    assert ds.sheet_name == "Kahve makineleri"
    assert ds.df.shape == (13, 11)
    assert "Sağlayıcı" in ds.df.columns
    assert "Tür" in ds.df.columns
    assert "Fiyat durumu" in ds.df.columns

    # Hyperlink display labels should be extracted cleanly (not NaN)
    assert ds.df.loc[0, "Web sitesi"] == "Portalda aç: Kaffeevollautomat"
    assert ds.df.loc[4, "Web sitesi"] == "coffee-stuff.de"
    assert ds.df.loc[4, "E-posta"] == "info@coffee-stuff.de"
    assert pd.isna(ds.df.loc[0, "E-posta"])
    assert "ÖNERİLEN" in str(ds.df.loc[0, "Not"])


def test_load_sheet2_sarf_ve_messe():
    raw = FIXTURE_XLSX.read_bytes()
    ds = load_uploaded_file(raw, FIXTURE_XLSX.name, sheet_name="Sarf ve Messe hizmetleri")
    assert ds.sheet_name == "Sarf ve Messe hizmetleri"
    assert ds.df.shape == (7, 4)
    assert list(ds.df.columns) == ["Kalem", "Fiyat (KDV hariç)", "Bağlantı", "Not"]
    assert ds.df.loc[0, "Bağlantı"] == "Portalda aç: Kaffee"
    assert ds.df.loc[4, "Bağlantı"] == "Portalda aç"
    assert ds.df.loc[6, "Bağlantı"] == "messe-muenchen.de"


@pytest.mark.parametrize("encoding", ["utf-8-sig", "cp1254", "latin-1"])
@pytest.mark.parametrize("delimiter", [",", ";", "\t"])
def test_csv_encodings_and_delimiters(encoding: str, delimiter: str):
    lines = [
        f"Şehir{delimiter}Sıcaklık{delimiter}Not",
        f"İstanbul{delimiter}22.5{delimiter}Güneşli",
        f"İzmir{delimiter}26.1{delimiter}Rüzgarlı",
    ]
    if encoding == "latin-1":
        # latin-1 cannot encode Turkish ş/ğ/İ, use latin-1 compatible text
        lines = [
            f"City{delimiter}Temp{delimiter}Note",
            f"München{delimiter}22.5{delimiter}Café",
            f"Köln{delimiter}26.1{delimiter}Straße",
        ]
    raw = "\n".join(lines).encode(encoding)
    ds = load_uploaded_file(raw, "sample.csv")
    assert ds.file_type == "CSV"
    assert ds.delimiter == delimiter
    assert ds.df.shape == (2, 3)


def test_invalid_and_empty_inputs():
    with pytest.raises(ValueError, match="empty"):
        load_uploaded_file(b"", "empty.csv")

    with pytest.raises(ValueError, match="empty"):
        get_excel_sheet_names(b"", "empty.xlsx")

    with pytest.raises(ValueError, match="Unsupported"):
        load_uploaded_file(b"hello", "notes.txt")
