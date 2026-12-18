"""Tests for core.plotter across all chart types, themes, and categorical/text-heavy edge cases."""

from __future__ import annotations

from pathlib import Path

import plotly.graph_objects as go
import pytest

from core.cleaner import CleaningConfig, clean_dataframe
from core.demo_data import load_demo_dataset
from core.loader import load_uploaded_file
from core.plotter import (
    CHART_TYPES,
    THEME_NAMES,
    THEMES,
    ChartConfig,
    build_plotly_figure,
    render_matplotlib_png,
)

FIXTURE_XLSX = Path(__file__).resolve().parent / "fixtures" / "messe_kahve_test.xlsx"
PNG_MAGIC = b"\x89PNG\r\n\x1a\n"


def test_publication_light_primary_color():
    assert THEMES["Publication Light"]["palette"][0] == "#14264A"


@pytest.mark.parametrize("chart_type", CHART_TYPES)
@pytest.mark.parametrize("theme", THEME_NAMES)
def test_all_charts_and_themes_on_demo(chart_type: str, theme: str):
    raw_df, _ = load_demo_dataset("Structural Sensor Logs")
    df, _ = clean_dataframe(raw_df, CleaningConfig())

    if chart_type == "Line Chart":
        cfg = ChartConfig("c1", chart_type, "Load over Time", x_col="Timestamp", y_col="Load_kN", color_col="Sensor_Zone", theme=theme)
    elif chart_type == "Bar Chart":
        cfg = ChartConfig("c2", chart_type, "Load by Zone", x_col="Sensor_Zone", y_col="Load_kN", theme=theme)
    elif chart_type == "Scatter Plot":
        cfg = ChartConfig("c3", chart_type, "Load vs Disp", x_col="Load_kN", y_col="Displacement_mm", show_trendline=True, theme=theme)
    elif chart_type == "Histogram":
        cfg = ChartConfig("c4", chart_type, "Load Dist", x_col="Load_kN", theme=theme)
    elif chart_type == "Box Plot":
        cfg = ChartConfig("c5", chart_type, "Load Box", x_col="Sensor_Zone", y_col="Load_kN", theme=theme)
    else:
        cfg = ChartConfig("c6", chart_type, "Corr Heatmap", theme=theme)

    fig = build_plotly_figure(df, cfg, lang="en")
    assert isinstance(fig, go.Figure)

    png = render_matplotlib_png(df, cfg, lang="en")
    assert png.startswith(PNG_MAGIC)


def test_categorical_edge_cases_on_fixture():
    raw = FIXTURE_XLSX.read_bytes()
    ds1 = load_uploaded_file(raw, FIXTURE_XLSX.name, sheet_name="Kahve makineleri")
    ds2 = load_uploaded_file(raw, FIXTURE_XLSX.name, sheet_name="Sarf ve Messe hizmetleri")

    # Bar Chart with non-numeric Y should raise localized ValueError
    bar_bad = ChartConfig("b1", "Bar Chart", "Bad Bar", x_col="Sağlayıcı", y_col="Fiyat")
    for lang in ("en", "tr"):
        with pytest.raises(ValueError):
            build_plotly_figure(ds1.df, bar_bad, lang=lang)
        with pytest.raises(ValueError):
            render_matplotlib_png(ds1.df, bar_bad, lang=lang)

    # Box Plot with non-numeric Y should raise localized ValueError
    box_bad = ChartConfig("bx1", "Box Plot", "Bad Box", x_col="Tür", y_col="Fiyat")
    for lang in ("en", "tr"):
        with pytest.raises(ValueError):
            build_plotly_figure(ds1.df, box_bad, lang=lang)
        with pytest.raises(ValueError):
            render_matplotlib_png(ds1.df, box_bad, lang=lang)

    # Line Chart with non-numeric Y should raise localized ValueError in Matplotlib fallback
    line_bad = ChartConfig("ln1", "Line Chart", "Bad Line", x_col="Kalem", y_col="Fiyat (KDV hariç)")
    with pytest.raises(ValueError):
        render_matplotlib_png(ds2.df, line_bad, lang="tr")

    # Categorical Histogram should succeed cleanly in both Plotly and Matplotlib
    hist_cat = ChartConfig("h1", "Histogram", "Provider Types", x_col="Fiyat durumu")
    fig = build_plotly_figure(ds1.df, hist_cat, lang="tr")
    assert isinstance(fig, go.Figure)
    png = render_matplotlib_png(ds1.df, hist_cat, lang="tr")
    assert png.startswith(PNG_MAGIC)

    # Correlation Heatmap on sheet 2 (no >=2 numeric cols) should raise localized ValueError
    hm_bad = ChartConfig("hm1", "Correlation Heatmap", "Heatmap")
    with pytest.raises(ValueError):
        build_plotly_figure(ds2.df, hm_bad, lang="tr")
