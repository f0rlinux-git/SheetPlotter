"""Tests for core.exporter (CSV, XLSX, A4 PDF in EN/TR with Turkish Unicode & €)."""

from __future__ import annotations

import io
from pathlib import Path

import openpyxl
import pytest

from core.cleaner import CleaningConfig, clean_dataframe
from core.exporter import export_csv_bytes, export_excel_bytes, generate_pdf_report
from core.loader import load_uploaded_file
from core.plotter import ChartConfig

FIXTURE_XLSX = Path(__file__).resolve().parent / "fixtures" / "messe_kahve_test.xlsx"


def test_export_csv_and_xlsx_turkish_fixture():
    raw = FIXTURE_XLSX.read_bytes()
    ds = load_uploaded_file(raw, FIXTURE_XLSX.name, sheet_name="Kahve makineleri")

    csv_bytes = export_csv_bytes(ds.df)
    assert csv_bytes.startswith(b"\xef\xbb\xbf")
    csv_text = csv_bytes.decode("utf-8-sig")
    assert "Sağlayıcı" in csv_text
    assert "149 €" in csv_text

    xlsx_bytes = export_excel_bytes(ds.df, sheet_name="Kahve makineleri")
    wb = openpyxl.load_workbook(io.BytesIO(xlsx_bytes))
    assert "Kahve makineleri" in wb.sheetnames
    ws = wb["Kahve makineleri"]
    assert ws["B1"].value == "Sağlayıcı"
    assert ws["A1"].font.bold is True


@pytest.mark.parametrize("lang", ["en", "tr"])
def test_generate_pdf_report_en_tr_with_turkish_unicode_and_euro(lang: str):
    raw = FIXTURE_XLSX.read_bytes()
    ds = load_uploaded_file(raw, FIXTURE_XLSX.name, sheet_name="Kahve makineleri")
    cleaned, log = clean_dataframe(ds.df, CleaningConfig(), lang=lang)

    charts = [
        ChartConfig(
            chart_id="q1",
            chart_type="Histogram",
            title="Fiyat Durumu Dağılımı (€) – Şube Özeti",
            x_col="Fiyat durumu",
            caption="Türkçe karakter testi: ğüşiöç İĞÜŞÖÇ ve € simgesi.",
        ),
        ChartConfig(
            chart_id="q2",
            chart_type="Bar Chart",
            title="Sağlayıcı Sıra Numaraları",
            x_col="Fiyat durumu",
            y_col="#",
            theme="Engineering Mono",
        ),
    ]

    pdf_bytes, engines = generate_pdf_report(
        df=cleaned,
        report_title="BAU 2027 Kahve Makinesi Raporu (€)",
        source_filename=FIXTURE_XLSX.name,
        cleaning_log=log,
        queued_charts=charts,
        report_subtitle="Münih Fuarı – Şirket İçi Değerlendirme",
        lang=lang,
    )

    assert pdf_bytes.startswith(b"%PDF-")
    assert len(pdf_bytes) > 5000
    assert len(engines) == 2
