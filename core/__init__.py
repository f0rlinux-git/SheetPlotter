"""Core modules for SheetPlotter."""

from core.cleaner import (
    MISSING_STRATEGIES,
    CleaningConfig,
    DataHealthSummary,
    analyze_dataframe,
    clean_dataframe,
    format_bytes,
)
from core.cli import main as cli_main
from core.demo_data import DEMO_DATASETS, load_demo_dataset
from core.exporter import (
    export_csv_bytes,
    export_excel_bytes,
    generate_pdf_report,
    sanitize_latin1,
)
from core.i18n import (
    SUPPORTED_LANGUAGES,
    column_profile_headers,
    normalize_lang,
    t,
    translate_chart_type,
    translate_strategy,
    translate_theme_name,
)
from core.loader import (
    LoadedDataset,
    detect_delimiter,
    detect_encoding,
    get_excel_sheet_names,
    load_uploaded_file,
)
from core.plotter import (
    CHART_TYPES,
    THEME_NAMES,
    THEMES,
    ChartConfig,
    build_plotly_figure,
    render_chart_png,
    render_matplotlib_png,
)

__all__ = [
    "CHART_TYPES",
    "CleaningConfig",
    "ChartConfig",
    "DEMO_DATASETS",
    "DataHealthSummary",
    "LoadedDataset",
    "MISSING_STRATEGIES",
    "SUPPORTED_LANGUAGES",
    "THEMES",
    "THEME_NAMES",
    "analyze_dataframe",
    "build_plotly_figure",
    "clean_dataframe",
    "cli_main",
    "column_profile_headers",
    "detect_delimiter",
    "detect_encoding",
    "export_csv_bytes",
    "export_excel_bytes",
    "format_bytes",
    "generate_pdf_report",
    "get_excel_sheet_names",
    "load_demo_dataset",
    "load_uploaded_file",
    "normalize_lang",
    "render_chart_png",
    "render_matplotlib_png",
    "sanitize_latin1",
    "t",
    "translate_chart_type",
    "translate_strategy",
    "translate_theme_name",
]
