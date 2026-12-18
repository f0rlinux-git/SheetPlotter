"""SheetPlotter — Local-first technical data cleaner, chart studio, and PDF report generator."""

from __future__ import annotations

import base64
import html
import uuid
from pathlib import Path

import pandas as pd
import streamlit as st

from core.cleaner import (
    MISSING_STRATEGIES,
    CleaningConfig,
    analyze_dataframe,
    clean_dataframe,
)
from core.demo_data import DEMO_DATASETS, load_demo_dataset
from core.exporter import export_csv_bytes, export_excel_bytes, generate_pdf_report
from core.i18n import (
    SUPPORTED_LANGUAGES,
    column_profile_headers,
    normalize_lang,
    t,
    translate_chart_type,
    translate_strategy,
    translate_theme_name,
)
from core.loader import get_excel_sheet_names, load_uploaded_file
from core.plotter import (
    CHART_TYPES,
    THEME_NAMES,
    THEMES,
    ChartConfig,
    build_plotly_figure,
    render_chart_png,
)

MAX_REPORT_CHARTS = 5
_ASSETS_DIR = Path(__file__).resolve().parent / "assets"
_FONT_CSS_PATH = _ASSETS_DIR / "fonts" / "figtree.css"
_LOGO_PNG_PATH = _ASSETS_DIR / "logo.png"
_LOGO_SVG_PATH = _ASSETS_DIR / "logo.svg"

_DEMO_I18N_PREFIX: dict[str, str] = {
    "Structural Sensor Logs": "demo.structural",
    "Monthly Network & Server Metrics": "demo.network",
}


def _load_font_css() -> str:
    """Read local Figtree @font-face CSS if available."""
    try:
        return _FONT_CSS_PATH.read_text(encoding="utf-8")
    except OSError:
        return ""


def _load_logo_data_uri() -> str:
    """Return a base64 data URI for assets/logo.png or assets/logo.svg, or empty string."""
    for path, mime in ((_LOGO_PNG_PATH, "image/png"), (_LOGO_SVG_PATH, "image/svg+xml")):
        try:
            if path.is_file():
                encoded = base64.b64encode(path.read_bytes()).decode("ascii")
                return f"data:{mime};base64,{encoded}"
        except OSError:
            continue
    return ""


st.set_page_config(
    page_title="SheetPlotter — Technical Data Studio",
    page_icon=str(_LOGO_PNG_PATH) if _LOGO_PNG_PATH.is_file() else None,
    layout="wide",
    initial_sidebar_state="expanded",
)


def _inject_styles(ui_theme: str = "light") -> None:
    """Inject Figtree font and eye-comfort Light / Dark workspace styling."""
    font_css = _load_font_css()
    is_dark = ui_theme == "dark"
    if is_dark:
        tokens = """
            --sp-paper: #12151C;
            --sp-surface: #1A1F2B;
            --sp-muted-surface: #161A24;
            --sp-hover-surface: #222938;
            --sp-border: #2A3142;
            --sp-border-strong: #3D4861;
            --sp-ink: #E6E9F0;
            --sp-slate: #9AA4B8;
            --sp-cobalt: #6EA0F5;
            --sp-btn-primary: #2F5AA8;
            --sp-btn-primary-hover: #3B6BC4;
            --sp-btn-primary-ink: #F8FAFC;
            --sp-code-bg: #202736;
            --sp-code-ink: #C9D7F8;
            color-scheme: dark;
        """
        gdg_tokens = """
            --gdg-bg-cell: #1A1F2B;
            --gdg-bg-cell-medium: #161A24;
            --gdg-bg-header: #161A24;
            --gdg-bg-header-has-focus: #222938;
            --gdg-bg-header-hovered: #222938;
            --gdg-bg-bubble: #222938;
            --gdg-bg-bubble-selected: #2F5AA8;
            --gdg-bg-search-result: #222938;
            --gdg-text-dark: #E6E9F0;
            --gdg-text-medium: #9AA4B8;
            --gdg-text-light: #9AA4B8;
            --gdg-text-header: #E6E9F0;
            --gdg-text-bubble: #E6E9F0;
            --gdg-border-color: #2A3142;
            --gdg-horizontal-border-color: #2A3142;
            --gdg-accent-color: #6EA0F5;
            --gdg-accent-light: rgba(110, 160, 245, 0.14);
        """
    else:
        tokens = """
            --sp-paper: #FAFAF9;
            --sp-surface: #FFFFFF;
            --sp-muted-surface: #F3F4F6;
            --sp-hover-surface: #EBEEF2;
            --sp-border: #E4E4E7;
            --sp-border-strong: #D4D4D8;
            --sp-ink: #18191C;
            --sp-slate: #52525B;
            --sp-cobalt: #14264A;
            --sp-btn-primary: #14264A;
            --sp-btn-primary-hover: #0F1D3A;
            --sp-btn-primary-ink: #FFFFFF;
            --sp-code-bg: #EEF2F6;
            --sp-code-ink: #14264A;
            color-scheme: light;
        """
        gdg_tokens = """
            --gdg-bg-cell: #FFFFFF;
            --gdg-bg-cell-medium: #F3F4F6;
            --gdg-bg-header: #F3F4F6;
            --gdg-bg-header-has-focus: #EBEEF2;
            --gdg-bg-header-hovered: #EBEEF2;
            --gdg-bg-bubble: #F3F4F6;
            --gdg-bg-bubble-selected: #14264A;
            --gdg-bg-search-result: #EEF2F6;
            --gdg-text-dark: #18191C;
            --gdg-text-medium: #52525B;
            --gdg-text-light: #52525B;
            --gdg-text-header: #18191C;
            --gdg-text-bubble: #18191C;
            --gdg-border-color: #E4E4E7;
            --gdg-horizontal-border-color: #E4E4E7;
            --gdg-accent-color: #14264A;
            --gdg-accent-light: rgba(20, 38, 74, 0.08);
        """

    dataframe_dark_css = (
        """
        .stApp [data-testid="stDataFrame"] canvas {
            filter: invert(0.90) hue-rotate(180deg);
        }
        """
        if is_dark
        else ""
    )

    st.markdown(
        f"""
        <style>
        {font_css}
        :root {{
            {tokens}
            --background-color: var(--sp-paper);
            --secondary-background-color: var(--sp-muted-surface);
            --text-color: var(--sp-ink);
            --primary-color: var(--sp-cobalt);
        }}
        html, body, [class*="css"], .stApp {{
            font-family: "Figtree", system-ui, -apple-system, sans-serif;
            color: var(--sp-ink);
        }}
        .stApp,
        [data-testid="stAppViewContainer"] {{
            background-color: var(--sp-paper);
            color: var(--sp-ink);
        }}
        header[data-testid="stHeader"] {{
            background-color: var(--sp-paper);
            border-bottom: 1px solid var(--sp-border);
        }}
        [data-testid="stDeployButton"],
        .stAppDeployButton,
        #MainMenu,
        [data-testid="stMainMenu"],
        footer {{
            display: none !important;
        }}
        [data-testid="stSidebarCollapseButton"],
        [data-testid="collapsedControl"],
        [data-testid="stExpandSidebarButton"] {{
            color: var(--sp-ink);
        }}
        section[data-testid="stSidebar"] {{
            background-color: var(--sp-muted-surface);
            border-right: 1px solid var(--sp-border);
            color: var(--sp-ink);
            font-weight: 480;
            letter-spacing: normal;
        }}
        section[data-testid="stSidebar"] * {{
            color: var(--sp-ink);
        }}
        section[data-testid="stSidebar"] [data-testid="stCaptionContainer"],
        section[data-testid="stSidebar"] [data-testid="stCaptionContainer"] * {{
            color: var(--sp-slate);
        }}
        .block-container {{
            padding-top: 3.5rem;
            padding-bottom: 2.5rem;
            max-width: 1360px;
        }}
        h1, h2, h3, h4, p, label, .stMarkdown, [data-testid="stCaptionContainer"] {{
            color: var(--sp-ink);
        }}
        [data-testid="stCaptionContainer"] {{
            color: var(--sp-slate);
        }}
        .ts-title {{
            font-family: "Figtree", system-ui, sans-serif;
            font-weight: 560;
            letter-spacing: normal;
            color: var(--sp-ink);
            margin: 0;
            line-height: 1.22;
        }}
        .sp-brand-row {{
            display: flex;
            align-items: center;
            gap: 0.55rem;
            margin: 0.2rem 0 0.25rem 0;
        }}
        .sp-brand-logo {{
            width: 28px;
            height: 28px;
            border-radius: 6px;
            flex-shrink: 0;
            object-fit: contain;
        }}
        .sp-brand {{
            font-size: 1.4rem;
            font-weight: 560;
            letter-spacing: normal;
            color: var(--sp-ink);
            margin: 0;
        }}
        .sp-tagline {{
            font-size: 0.875rem;
            color: var(--sp-slate);
            line-height: 1.45;
            margin-bottom: 0.75rem;
        }}
        .sp-intro {{
            font-size: 1rem;
            color: var(--sp-ink);
            line-height: 1.55;
            max-width: 66ch;
            margin: 0.4rem 0 0.75rem 0;
        }}
        .sp-hint {{
            font-size: 0.92rem;
            color: var(--sp-slate);
            margin-bottom: 1.1rem;
        }}
        .sp-status-line {{
            font-size: 0.88rem;
            font-weight: 560;
            color: var(--sp-cobalt);
            border-left: 2px solid var(--sp-cobalt);
            padding-left: 0.55rem;
            margin: 0.35rem 0 0.5rem 0;
        }}
        .sp-status-line.is-raw {{
            color: var(--sp-slate);
            border-left-color: var(--sp-border-strong);
        }}
        .sp-meta-strip {{
            background-color: var(--sp-surface);
            border: 1px solid var(--sp-border);
            border-radius: 6px;
            padding: 0.55rem 0.85rem;
            font-size: 0.85rem;
            color: var(--sp-slate);
            margin: 0.65rem 0 1rem 0;
        }}
        .sp-log-box {{
            background-color: var(--sp-surface);
            border: 1px solid var(--sp-border);
            border-left: 3px solid var(--sp-cobalt);
            border-radius: 6px;
            padding: 0.8rem 1rem;
            font-size: 0.88rem;
            line-height: 1.55;
            color: var(--sp-ink);
        }}
        .sp-swatch-row {{
            display: flex;
            flex-wrap: wrap;
            align-items: center;
            gap: 0.45rem;
            padding: 0.45rem 0.65rem;
            background-color: var(--sp-surface);
            border: 1px solid var(--sp-border);
            border-radius: 6px;
            margin: 0.25rem 0 0.75rem 0;
        }}
        .sp-swatch-label {{
            font-size: 0.78rem;
            color: var(--sp-slate);
            margin-right: 0.25rem;
        }}
        .sp-swatch-dot {{
            width: 14px;
            height: 14px;
            border-radius: 3px;
            border: 1px solid var(--sp-border-strong);
            display: inline-block;
            flex-shrink: 0;
        }}
        .sp-author-footer {{
            margin-top: 0.85rem;
            padding-top: 0.65rem;
            border-top: 1px solid var(--sp-border);
            display: flex;
            align-items: center;
            justify-content: space-between;
            gap: 0.4rem;
            font-size: 0.78rem;
            color: var(--sp-slate);
        }}
        .sp-author-footer a {{
            display: inline-flex;
            align-items: center;
            gap: 0.35rem;
            color: var(--sp-ink);
            text-decoration: none;
            font-weight: 560;
        }}
        .sp-author-footer a:hover {{
            color: var(--sp-cobalt);
            text-decoration: underline;
        }}
        .stApp [data-testid="stFileUploaderDropzone"] {{
            background-color: var(--sp-surface) !important;
            border: 1px dashed var(--sp-border-strong) !important;
            color: var(--sp-ink) !important;
        }}
        .stApp [data-testid="stFileUploaderDropzone"]:hover {{
            border-color: var(--sp-cobalt) !important;
            background-color: var(--sp-hover-surface) !important;
        }}
        .stApp [data-testid="stFileUploaderDropzone"] small,
        .stApp [data-testid="stFileUploaderDropzone"] span,
        .stApp [data-testid="stFileUploaderDropzoneInstructions"] * {{
            color: var(--sp-slate) !important;
        }}
        .stApp [data-testid="stFileUploaderDropzone"] button {{
            background-color: var(--sp-surface) !important;
            border: 1.5px solid var(--sp-border-strong) !important;
            color: var(--sp-ink) !important;
        }}
        .stApp [data-testid="stFileUploaderDropzone"] button:hover {{
            background-color: var(--sp-hover-surface) !important;
            border-color: var(--sp-cobalt) !important;
            color: var(--sp-cobalt) !important;
        }}
        .stApp [data-baseweb="select"] > div,
        .stApp [data-baseweb="base-input"],
        .stApp [data-baseweb="input"],
        .stApp [data-baseweb="input"] > div,
        .stApp [data-testid="stSelectbox"] > div > div,
        .stApp [data-testid="stTextInput"] > div > div,
        section[data-testid="stSidebar"] [data-baseweb="select"] > div,
        section[data-testid="stSidebar"] [data-baseweb="base-input"],
        section[data-testid="stSidebar"] [data-baseweb="input"],
        section[data-testid="stSidebar"] [data-baseweb="input"] > div {{
            background-color: var(--sp-surface) !important;
            border-color: var(--sp-border-strong) !important;
            color: var(--sp-ink) !important;
        }}
        .stApp [data-baseweb="select"] > div > div,
        .stApp [data-baseweb="select"] span,
        .stApp [data-baseweb="select"] div[value],
        .stApp [data-baseweb="base-input"] > div,
        .stApp [data-baseweb="select"] input,
        .stApp [data-baseweb="input"] input,
        .stApp [data-baseweb="base-input"] input,
        .stApp [data-testid="stTextInput"] input,
        .stApp textarea,
        section[data-testid="stSidebar"] [data-baseweb="select"] > div > div,
        section[data-testid="stSidebar"] [data-baseweb="select"] span,
        section[data-testid="stSidebar"] [data-baseweb="select"] div[value],
        section[data-testid="stSidebar"] [data-baseweb="base-input"] > div,
        section[data-testid="stSidebar"] [data-baseweb="select"] input,
        section[data-testid="stSidebar"] [data-baseweb="input"] input,
        section[data-testid="stSidebar"] [data-baseweb="base-input"] input {{
            background-color: transparent !important;
        }}
        .stApp [data-baseweb="select"] div,
        .stApp [data-baseweb="select"] span,
        .stApp [data-baseweb="select"] input,
        .stApp [data-baseweb="input"] input,
        .stApp [data-baseweb="base-input"] input,
        .stApp [data-testid="stSelectbox"] div,
        .stApp [data-testid="stTextInput"] input,
        .stApp textarea,
        section[data-testid="stSidebar"] [data-baseweb="select"] div,
        section[data-testid="stSidebar"] [data-baseweb="select"] span,
        section[data-testid="stSidebar"] [data-baseweb="select"] input,
        section[data-testid="stSidebar"] [data-baseweb="input"] input,
        section[data-testid="stSidebar"] [data-baseweb="base-input"] input {{
            color: var(--sp-ink) !important;
            -webkit-text-fill-color: var(--sp-ink) !important;
        }}
        .stApp [data-baseweb="select"] svg,
        section[data-testid="stSidebar"] [data-baseweb="select"] svg {{
            fill: var(--sp-slate) !important;
            color: var(--sp-slate) !important;
        }}
        div[data-baseweb="popover"],
        div[data-baseweb="popover"] > div,
        ul[role="listbox"] {{
            background-color: var(--sp-surface) !important;
            border: 1px solid var(--sp-border) !important;
            color: var(--sp-ink) !important;
        }}
        li[role="option"] {{
            background-color: var(--sp-surface) !important;
            color: var(--sp-ink) !important;
        }}
        li[role="option"]:hover,
        li[role="option"][aria-selected="true"] {{
            background-color: var(--sp-hover-surface) !important;
            color: var(--sp-ink) !important;
        }}
        div[data-testid="stMetric"] {{
            background-color: var(--sp-surface);
            border: 1px solid var(--sp-border);
            border-radius: 6px;
            padding: 0.7rem 0.9rem;
        }}
        div[data-testid="stMetric"] [data-testid="stMetricLabel"] {{
            color: var(--sp-slate) !important;
        }}
        .stApp [data-testid="stMetricDelta"],
        .stApp [data-testid="stMetricDelta"] > div {{
            background-color: var(--sp-hover-surface) !important;
            color: var(--sp-slate) !important;
            border-radius: 4px;
        }}
        .stApp [data-testid="stMetricDelta"] svg {{
            fill: currentColor !important;
        }}
        div[data-testid="stMetric"] [data-testid="stMetricValue"] {{
            color: var(--sp-ink) !important;
        }}
        div[data-testid="stTabs"] button[role="tab"] {{
            font-family: "Figtree", system-ui, sans-serif;
            font-weight: 480;
            letter-spacing: normal;
            color: var(--sp-slate);
        }}
        div[data-testid="stTabs"] button[role="tab"]:hover {{
            color: var(--sp-ink);
        }}
        div[data-testid="stTabs"] button[role="tab"][aria-selected="true"] {{
            color: var(--sp-cobalt);
            font-weight: 560;
        }}
        div[data-testid="stDataFrame"] {{
            {gdg_tokens}
            background-color: var(--sp-surface);
            border: 1px solid var(--sp-border);
            border-radius: 6px;
        }}
        {dataframe_dark_css}
        [data-testid="stExpander"] {{
            background-color: var(--sp-surface);
            border: 1px solid var(--sp-border);
            border-radius: 6px;
        }}
        [data-testid="stExpander"] summary,
        [data-testid="stExpander"] summary * {{
            color: var(--sp-ink);
        }}
        [data-testid="stAlert"] {{
            background-color: var(--sp-surface);
            border: 1px solid var(--sp-border);
            color: var(--sp-ink);
        }}
        .stApp code,
        .stApp pre,
        section[data-testid="stSidebar"] code,
        section[data-testid="stSidebar"] pre {{
            background-color: var(--sp-code-bg) !important;
            color: var(--sp-code-ink) !important;
            border-radius: 4px;
        }}
        [data-testid="stToast"] {{
            background-color: var(--sp-surface);
            border: 1px solid var(--sp-border-strong);
            color: var(--sp-ink);
        }}
        [data-testid="stTooltipHoverTarget"],
        div[data-baseweb="tooltip"] {{
            color: var(--sp-slate);
        }}
        div[data-baseweb="tooltip"] > div {{
            background-color: var(--sp-surface);
            color: var(--sp-ink);
            border: 1px solid var(--sp-border-strong);
        }}
        .stApp .stButton > button,
        .stApp .stDownloadButton > button,
        .stApp [data-testid="stBaseButton-secondary"],
        section[data-testid="stSidebar"] [data-testid="stBaseButton-secondary"] {{
            font-family: "Figtree", system-ui, sans-serif;
            font-weight: 560;
            letter-spacing: normal;
            border-radius: 6px;
            border: 1.5px solid var(--sp-border-strong) !important;
            background-color: var(--sp-surface) !important;
            color: var(--sp-ink) !important;
            transition: border-color 160ms ease-out, background-color 160ms ease-out, transform 90ms ease-out;
        }}
        .stApp .stButton > button:hover:not(:disabled),
        .stApp .stDownloadButton > button:hover:not(:disabled),
        .stApp [data-testid="stBaseButton-secondary"]:hover:not(:disabled),
        section[data-testid="stSidebar"] [data-testid="stBaseButton-secondary"]:hover:not(:disabled) {{
            border-color: var(--sp-cobalt) !important;
            color: var(--sp-cobalt) !important;
            background-color: var(--sp-hover-surface) !important;
        }}
        .stApp .stButton > button:focus-visible,
        .stApp .stDownloadButton > button:focus-visible {{
            outline: 2px solid var(--sp-cobalt);
            outline-offset: 2px;
        }}
        .stApp .stButton > button:active:not(:disabled),
        .stApp .stDownloadButton > button:active:not(:disabled) {{
            transform: scale(0.986);
        }}
        .stApp .stButton > button[kind="primary"],
        .stApp [data-testid="stBaseButton-primary"],
        section[data-testid="stSidebar"] [data-testid="stBaseButton-primary"] {{
            background-color: var(--sp-btn-primary) !important;
            border-color: var(--sp-btn-primary) !important;
            color: var(--sp-btn-primary-ink) !important;
        }}
        .stApp .stButton > button[kind="primary"] *,
        .stApp [data-testid="stBaseButton-primary"] *,
        section[data-testid="stSidebar"] [data-testid="stBaseButton-primary"] * {{
            color: var(--sp-btn-primary-ink) !important;
            background-color: transparent !important;
        }}
        .stApp .stButton > button[kind="primary"]:hover:not(:disabled),
        .stApp [data-testid="stBaseButton-primary"]:hover:not(:disabled),
        section[data-testid="stSidebar"] [data-testid="stBaseButton-primary"]:hover:not(:disabled) {{
            background-color: var(--sp-btn-primary-hover) !important;
            border-color: var(--sp-btn-primary-hover) !important;
            color: var(--sp-btn-primary-ink) !important;
        }}
        .stApp .stButton > button[kind="primary"]:hover:not(:disabled) *,
        .stApp [data-testid="stBaseButton-primary"]:hover:not(:disabled) *,
        section[data-testid="stSidebar"] [data-testid="stBaseButton-primary"]:hover:not(:disabled) * {{
            color: var(--sp-btn-primary-ink) !important;
            background-color: transparent !important;
        }}
        ::-webkit-scrollbar {{
            width: 8px;
            height: 8px;
        }}
        ::-webkit-scrollbar-track {{
            background: var(--sp-paper);
        }}
        ::-webkit-scrollbar-thumb {{
            background: var(--sp-border-strong);
            border-radius: 4px;
        }}
        @media (prefers-reduced-motion: reduce) {{
            *, *::before, *::after {{
                animation-duration: 0.01ms !important;
                animation-iteration-count: 1 !important;
                transition-duration: 0.01ms !important;
                scroll-behavior: auto !important;
            }}
        }}
        </style>
        """,
        unsafe_allow_html=True,
    )


def init_session_state() -> None:
    """Initialize all persistent session state keys."""
    defaults: dict[str, object] = {
        "lang": "en",
        "ui_theme": "light",
        "raw_df": None,
        "cleaned_df": None,
        "dataset_meta": None,
        "cleaning_config": CleaningConfig(),
        "cleaning_log": [],
        "is_cleaned": False,
        "report_queue": [],
        "report_title": t("export.default_report_title", "en"),
        "report_subtitle": "",
        "generated_pdf_bytes": None,
        "generated_pdf_engines": [],
        "data_source_key": None,
    }
    for key, value in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = value
    st.session_state["lang"] = normalize_lang(st.session_state.get("lang"))


def _demo_display_name(demo_key: str, lang: str) -> str:
    """Return localized display name for a demo dataset key."""
    prefix = _DEMO_I18N_PREFIX.get(demo_key)
    if prefix:
        return t(f"{prefix}.name", lang)
    return demo_key


def _demo_display_desc(demo_key: str, lang: str) -> str:
    """Return localized description for a demo dataset key."""
    prefix = _DEMO_I18N_PREFIX.get(demo_key)
    if prefix:
        return t(f"{prefix}.desc", lang)
    return DEMO_DATASETS.get(demo_key, "")


def _set_active_dataset(
    df: pd.DataFrame,
    meta: dict[str, object],
    source_key: str,
    lang: str,
) -> None:
    """Load a new dataset into session state and reset derived artifacts."""
    st.session_state["raw_df"] = df
    st.session_state["cleaned_df"] = None
    st.session_state["dataset_meta"] = meta
    st.session_state["cleaning_log"] = []
    st.session_state["is_cleaned"] = False
    st.session_state["report_queue"] = []
    st.session_state["generated_pdf_bytes"] = None
    st.session_state["generated_pdf_engines"] = []
    st.session_state["data_source_key"] = source_key

    stem = Path(str(meta.get("filename", "dataset"))).stem.replace("_", " ").title()
    suffix = t("export.default_report_title_suffix", lang)
    st.session_state["report_title"] = f"{stem} — {suffix}"


def reset_workspace(lang: str) -> None:
    """Clear the active dataset and all generated outputs."""
    st.session_state["raw_df"] = None
    st.session_state["cleaned_df"] = None
    st.session_state["dataset_meta"] = None
    st.session_state["cleaning_log"] = []
    st.session_state["is_cleaned"] = False
    st.session_state["report_queue"] = []
    st.session_state["generated_pdf_bytes"] = None
    st.session_state["generated_pdf_engines"] = []
    st.session_state["data_source_key"] = None
    st.session_state["report_title"] = t("export.default_report_title", lang)


def get_active_df() -> pd.DataFrame | None:
    """Return the cleaned dataframe if available, otherwise the raw dataframe."""
    if st.session_state["is_cleaned"] and st.session_state["cleaned_df"] is not None:
        return st.session_state["cleaned_df"]
    return st.session_state["raw_df"]


def _load_demo(demo_name: str, lang: str) -> None:
    """Load a built-in demo dataset and notify the user."""
    df, filename = load_demo_dataset(demo_name)
    _set_active_dataset(
        df=df,
        meta={
            "filename": filename,
            "file_type": "Demo CSV",
            "encoding": "utf-8",
            "delimiter": ",",
            "sheet_name": None,
        },
        source_key=f"demo::{demo_name}",
        lang=lang,
    )
    st.toast(t("sidebar.demo_loaded_toast", lang, name=_demo_display_name(demo_name, lang)))


def render_sidebar() -> str:
    """Render directory sidebar and return the active normalized language."""
    with st.sidebar:
        current_lang = normalize_lang(st.session_state.get("lang"))
        lang_idx = SUPPORTED_LANGUAGES.index(current_lang)
        selected_lang = st.radio(
            t("lang.label", current_lang),
            options=list(SUPPORTED_LANGUAGES),
            index=lang_idx,
            format_func=lambda code: t(f"lang.{code}", current_lang),
            horizontal=True,
            key="lang_selector",
        )
        if selected_lang != current_lang:
            st.session_state["lang"] = selected_lang
            if st.session_state["raw_df"] is None:
                st.session_state["report_title"] = t("export.default_report_title", selected_lang)
            st.rerun()

        lang = normalize_lang(st.session_state["lang"])

        current_theme = "dark" if st.session_state.get("ui_theme") == "dark" else "light"
        theme_options = ("light", "dark")
        selected_theme = st.radio(
            t("theme.label", lang),
            options=list(theme_options),
            index=theme_options.index(current_theme),
            format_func=lambda mode: t(f"theme.{mode}", lang),
            horizontal=True,
            key="theme_selector",
        )
        if selected_theme != current_theme:
            st.session_state["ui_theme"] = selected_theme
            st.session_state["chart_theme_selector"] = (
                "Modern Dark" if selected_theme == "dark" else "Publication Light"
            )
            st.rerun()

        logo_uri = _load_logo_data_uri()
        logo_img = (
            f"<img src='{logo_uri}' alt='{html.escape(t('app.brand', lang))}' width='28' height='28' class='sp-brand-logo' />"
            if logo_uri
            else ""
        )
        st.markdown(
            f"<div class='sp-brand-row'>{logo_img}<div class='sp-brand ts-title'>{html.escape(t('app.brand', lang))}</div></div>",
            unsafe_allow_html=True,
        )
        st.markdown(f"<div class='sp-tagline'>{html.escape(t('app.tagline', lang))}</div>", unsafe_allow_html=True)

        st.subheader(t("sidebar.upload_heading", lang))
        uploaded = st.file_uploader(
            t("sidebar.upload_label", lang),
            type=["csv", "xlsx", "xls"],
            help=t("sidebar.upload_help", lang),
        )

        if uploaded is not None:
            raw_bytes = uploaded.getvalue()
            ext = Path(uploaded.name).suffix.lower()
            selected_sheet: str | None = None

            if ext in {".xlsx", ".xls"}:
                try:
                    sheets = get_excel_sheet_names(raw_bytes, uploaded.name)
                    if len(sheets) > 1:
                        selected_sheet = st.selectbox(
                            t("sidebar.select_sheet", lang),
                            options=sheets,
                            key=f"sheet_sel_{uploaded.name}_{len(raw_bytes)}",
                        )
                    elif sheets:
                        selected_sheet = sheets[0]
                except Exception as exc:
                    st.error(t("sidebar.sheet_inspect_error", lang, error=str(exc)))

            source_key = f"upload::{uploaded.name}::{len(raw_bytes)}::{selected_sheet}"
            if st.session_state["data_source_key"] != source_key:
                try:
                    loaded = load_uploaded_file(raw_bytes, uploaded.name, sheet_name=selected_sheet)
                    _set_active_dataset(
                        df=loaded.df,
                        meta={
                            "filename": loaded.filename,
                            "file_type": loaded.file_type,
                            "encoding": loaded.encoding,
                            "delimiter": loaded.delimiter,
                            "sheet_name": loaded.sheet_name,
                        },
                        source_key=source_key,
                        lang=lang,
                    )
                    st.toast(t("sidebar.loaded_toast", lang, filename=loaded.filename))
                except Exception as exc:
                    st.error(t("sidebar.load_error", lang, error=str(exc)))

        st.subheader(t("sidebar.demo_heading", lang))
        demo_choice = st.selectbox(
            t("sidebar.demo_select", lang),
            options=list(DEMO_DATASETS.keys()),
            format_func=lambda key: _demo_display_name(key, lang),
            help=t("sidebar.demo_help", lang),
        )
        st.caption(_demo_display_desc(demo_choice, lang))
        if st.button(t("sidebar.demo_load_btn", lang), use_container_width=True, type="primary"):
            _load_demo(demo_choice, lang)
            st.rerun()

        if st.session_state["raw_df"] is not None:
            meta = st.session_state["dataset_meta"] or {}
            active_df = get_active_df()
            st.subheader(t("sidebar.workspace_heading", lang))
            st.markdown(f"**{t('sidebar.file_label', lang)}:** `{meta.get('filename', 'dataset')}`")
            if meta.get("sheet_name"):
                st.markdown(f"**{t('sidebar.sheet_label', lang)}:** `{meta['sheet_name']}`")
            if active_df is not None:
                shape_text = t("sidebar.shape_value", lang, rows=active_df.shape[0], cols=active_df.shape[1])
                st.markdown(f"**{t('sidebar.shape_label', lang)}:** {shape_text}")

            is_cleaned = bool(st.session_state["is_cleaned"])
            status_text = t("sidebar.status_cleaned" if is_cleaned else "sidebar.status_raw", lang)
            status_cls = "sp-status-line" if is_cleaned else "sp-status-line is-raw"
            st.markdown(f"<div class='{status_cls}'>{html.escape(status_text)}</div>", unsafe_allow_html=True)

            st.caption(
                t(
                    "sidebar.report_queue",
                    lang,
                    count=len(st.session_state["report_queue"]),
                    max_count=MAX_REPORT_CHARTS,
                )
            )

            if st.button(t("sidebar.reset_btn", lang), use_container_width=True):
                reset_workspace(lang)
                st.rerun()

        if st.button(t("sidebar.clear_cache_btn", lang), key="clear_cache_btn", use_container_width=True):
            st.cache_data.clear()
            st.cache_resource.clear()
            st.toast(t("sidebar.cache_cleared_toast", lang))

        github_svg = (
            "<svg width='14' height='14' viewBox='0 0 16 16' fill='currentColor' aria-hidden='true'>"
            "<path d='M8 0C3.58 0 0 3.58 0 8c0 3.54 2.29 6.53 5.47 7.59.4.07.55-.17.55-.38 "
            "0-.19-.01-.82-.01-1.49-2.01.37-2.53-.49-2.69-.94-.09-.23-.48-.94-.82-1.13-.28-.15-.68-.52-.01-.53."
            "63-.01 1.08.58 1.23.82.72 1.21 1.87.87 2.33.66.07-.52.28-.87.51-1.07-1.78-.2-3.64-.89-3.64-3.95 "
            "0-.87.31-1.59.82-2.15-.08-.2-.36-1.02.08-2.12 0 0 .67-.21 2.2.82.64-.18 1.32-.27 2-.27.68 0 "
            "1.36.09 2 .27 1.53-1.04 2.2-.82 2.2-.82.44 1.1.16 1.92.08 2.12.51.56.82 1.27.82 2.15 0 3.07-1.87 "
            "3.75-3.65 3.95.29.25.54.73.54 1.48 0 1.07-.01 1.93-.01 2.2 0 .21.15.46.55.38A8.013 8.013 0 0016 8c0-4.42-3.58-8-8-8z'/>"
            "</svg>"
        )
        created_by = html.escape(t("footer.created_by", lang))
        footer_html = (
            f"<div class='sp-author-footer'>"
            f"<span>{created_by}</span> "
            f"<a href='https://github.com/f0rlinux-git' target='_blank' rel='noopener noreferrer'>"
            f"{github_svg}<span>f0rlinux-git</span>"
            f"</a></div>"
        )
        st.markdown(footer_html, unsafe_allow_html=True)

        return lang


def render_empty_state(lang: str) -> None:
    """Render direct, clutter-free workspace intro when no dataset is loaded."""
    st.markdown(f"<h1 class='ts-title'>{html.escape(t('empty.title', lang))}</h1>", unsafe_allow_html=True)
    st.markdown(f"<p class='sp-intro'>{html.escape(t('empty.intro', lang))}</p>", unsafe_allow_html=True)
    st.markdown(f"<p class='sp-hint'>{html.escape(t('empty.hint', lang))}</p>", unsafe_allow_html=True)

    st.subheader(t("empty.try_demo", lang))
    b1, b2, _ = st.columns([1.2, 1.2, 2.2])
    if b1.button(t("empty.load_structural", lang), use_container_width=True, type="primary"):
        _load_demo("Structural Sensor Logs", lang)
        st.rerun()
    if b2.button(t("empty.load_network", lang), use_container_width=True):
        _load_demo("Monthly Network & Server Metrics", lang)
        st.rerun()


def render_overview_tab(raw_df: pd.DataFrame, lang: str) -> None:
    """Render Overview tab with grouped metrics, metadata strip, preview, and column inspector."""
    health = analyze_dataframe(raw_df)
    meta = st.session_state["dataset_meta"] or {}

    m1, m2, m3, m4, m5 = st.columns(5)
    m1.metric(t("overview.rows", lang), f"{health.row_count:,}")
    m2.metric(t("overview.columns", lang), f"{health.col_count:,}")
    m3.metric(
        t("overview.missing_cells", lang),
        f"{health.missing_cells:,}",
        t("overview.missing_pct_sub", lang, pct=health.missing_pct),
        delta_color="off",
    )
    m4.metric(t("overview.duplicate_rows", lang), f"{health.duplicate_rows:,}")
    m5.metric(t("overview.memory_usage", lang), health.memory_human)

    meta_parts = [
        f"{t('overview.source', lang)}: {meta.get('filename', 'N/A')}",
        f"{t('overview.format', lang)}: {meta.get('file_type', 'N/A')}",
    ]
    if meta.get("encoding"):
        meta_parts.append(f"{t('overview.encoding', lang)}: {meta['encoding']}")
    if meta.get("delimiter"):
        delim_key_map = {
            "\t": "overview.delim_tab",
            ";": "overview.delim_semicolon",
            ",": "overview.delim_comma",
        }
        raw_delim = str(meta["delimiter"])
        delim_label = t(delim_key_map[raw_delim], lang) if raw_delim in delim_key_map else raw_delim
        meta_parts.append(f"{t('overview.delimiter', lang)}: {delim_label}")
    if meta.get("sheet_name"):
        meta_parts.append(f"{t('overview.sheet', lang)}: {meta['sheet_name']}")
    st.markdown(
        f"<div class='sp-meta-strip'>{html.escape('  |  '.join(meta_parts))}</div>",
        unsafe_allow_html=True,
    )

    st.subheader(t("overview.preview_heading", lang))
    st.dataframe(raw_df, use_container_width=True, height=340)

    st.subheader(t("overview.inspector_heading", lang))
    localized_profile = health.column_profile.rename(columns=column_profile_headers(lang))
    st.dataframe(localized_profile, use_container_width=True, hide_index=True)

    num_df = raw_df.select_dtypes(include="number")
    with st.expander(t("overview.stats_heading", lang), expanded=False):
        if num_df.empty:
            st.info(t("overview.no_numeric_stats", lang))
        else:
            st.dataframe(num_df.describe().T, use_container_width=True)


def render_clean_tab(raw_df: pd.DataFrame, lang: str) -> None:
    """Render Clean tab with controls beside live Before/After deltas and audit log."""
    cfg: CleaningConfig = st.session_state["cleaning_config"]
    ctrl_col, proof_col = st.columns([1, 1.65], gap="large")

    with ctrl_col:
        with st.container(border=True):
            st.subheader(t("clean.config_heading", lang))
            trim_ws = st.checkbox(
                t("clean.trim_ws", lang),
                value=cfg.trim_whitespace,
            )
            remove_dups = st.checkbox(
                t("clean.remove_dups", lang),
                value=cfg.remove_duplicates,
            )
            auto_parse = st.checkbox(
                t("clean.auto_parse", lang),
                value=cfg.auto_parse_types,
            )
            strategy_idx = (
                MISSING_STRATEGIES.index(cfg.missing_strategy)
                if cfg.missing_strategy in MISSING_STRATEGIES
                else 0
            )
            missing_strategy = st.selectbox(
                t("clean.missing_strategy", lang),
                options=list(MISSING_STRATEGIES),
                index=strategy_idx,
                format_func=lambda s: translate_strategy(s, lang),
            )

            btn1, btn2 = st.columns(2)
            if btn1.button(t("clean.apply_btn", lang), type="primary", use_container_width=True):
                new_cfg = CleaningConfig(
                    trim_whitespace=trim_ws,
                    remove_duplicates=remove_dups,
                    auto_parse_types=auto_parse,
                    missing_strategy=missing_strategy,
                )
                cleaned_df, log = clean_dataframe(raw_df, new_cfg, lang=lang)
                st.session_state["cleaning_config"] = new_cfg
                st.session_state["cleaned_df"] = cleaned_df
                st.session_state["cleaning_log"] = log
                st.session_state["is_cleaned"] = True
                st.session_state["generated_pdf_bytes"] = None
                st.toast(t("clean.applied_toast", lang))
                st.rerun()

            if btn2.button(
                t("clean.reset_btn", lang),
                use_container_width=True,
                disabled=not st.session_state["is_cleaned"],
            ):
                st.session_state["cleaned_df"] = None
                st.session_state["cleaning_log"] = []
                st.session_state["is_cleaned"] = False
                st.session_state["generated_pdf_bytes"] = None
                st.toast(t("clean.reverted_toast", lang))
                st.rerun()

    with proof_col:
        if st.session_state["is_cleaned"] and st.session_state["cleaned_df"] is not None:
            cleaned_df: pd.DataFrame = st.session_state["cleaned_df"]
            raw_health = analyze_dataframe(raw_df)
            clean_health = analyze_dataframe(cleaned_df)

            st.subheader(t("clean.comparison_heading", lang))
            k1, k2, k3, k4 = st.columns(4)
            k1.metric(
                t("clean.rows", lang),
                f"{clean_health.row_count:,}",
                f"{clean_health.row_count - raw_health.row_count:+,}",
            )
            k2.metric(
                t("clean.missing_cells", lang),
                f"{clean_health.missing_cells:,}",
                f"{clean_health.missing_cells - raw_health.missing_cells:+,}",
                delta_color="inverse",
            )
            k3.metric(
                t("clean.duplicate_rows", lang),
                f"{clean_health.duplicate_rows:,}",
                f"{clean_health.duplicate_rows - raw_health.duplicate_rows:+,}",
                delta_color="inverse",
            )
            k4.metric(
                t("clean.memory_usage", lang),
                clean_health.memory_human,
                t("clean.raw_memory", lang, mem=raw_health.memory_human),
                delta_color="off",
            )

            st.subheader(t("clean.audit_log_heading", lang))
            log_entries: list[str] = st.session_state["cleaning_log"]
            log_items = "".join(f"<div>• {html.escape(str(entry))}</div>" for entry in log_entries)
            st.markdown(f"<div class='sp-log-box'>{log_items}</div>", unsafe_allow_html=True)

            st.subheader(t("clean.preview_heading", lang))
            st.dataframe(cleaned_df, use_container_width=True, height=320)
        else:
            st.info(t("clean.prompt_info", lang))


def _render_theme_swatches(theme_name: str, lang: str) -> None:
    """Render visual color swatches for the selected chart theme."""
    theme = THEMES.get(theme_name, THEMES["Publication Light"])
    swatches = [theme["paper_bg"]] + list(theme["palette"][:6])
    dots = "".join(
        f"<span class='sp-swatch-dot' style='background-color:{html.escape(color)};'></span>"
        for color in swatches
    )
    label = html.escape(t("charts.theme_palette", lang))
    st.markdown(
        f"<div class='sp-swatch-row'><span class='sp-swatch-label'>{label}</span>{dots}</div>",
        unsafe_allow_html=True,
    )


def render_chart_studio_tab(active_df: pd.DataFrame, lang: str) -> None:
    """Render Charts tab with controls beside live Plotly preview and PNG/PDF actions."""
    all_cols = active_df.columns.tolist()
    numeric_cols = active_df.select_dtypes(include="number").columns.tolist()
    if not all_cols:
        st.warning(t("charts.no_columns", lang))
        return

    status_text = t(
        "charts.status_cleaned" if st.session_state["is_cleaned"] else "charts.status_raw",
        lang,
    )
    st.caption(
        t(
            "charts.plotting_from",
            lang,
            status=status_text,
            rows=active_df.shape[0],
            cols=active_df.shape[1],
        )
    )

    ctrl_col, preview_col = st.columns([1, 2.2], gap="large")

    with ctrl_col:
        chart_type = st.selectbox(
            t("charts.chart_type", lang),
            options=list(CHART_TYPES),
            format_func=lambda c: translate_chart_type(c, lang),
        )
        st.session_state.setdefault(
            "chart_theme_selector",
            "Modern Dark" if st.session_state.get("ui_theme") == "dark" else "Publication Light",
        )
        theme_name = st.selectbox(
            t("charts.visual_theme", lang),
            options=list(THEME_NAMES),
            format_func=lambda th: translate_theme_name(th, lang),
            key="chart_theme_selector",
        )
        _render_theme_swatches(theme_name, lang)

        x_col: str | None = None
        y_col: str | None = None
        color_col: str | None = None
        barmode = "group"
        show_trendline = False
        nbins = 30

        none_sentinel = "__NONE__"
        auto_count_sentinel = "__AUTO_COUNT__"

        if chart_type == "Correlation Heatmap":
            st.caption(t("charts.heatmap_note", lang))
        elif chart_type == "Histogram":
            hist_opts = numeric_cols if numeric_cols else all_cols
            x_col = st.selectbox(t("charts.value_col_x", lang), options=hist_opts)
            nbins = st.slider(t("charts.nbins", lang), min_value=5, max_value=80, value=30)
            color_choice = st.selectbox(
                t("charts.group_color_opt", lang),
                options=[none_sentinel] + all_cols,
                format_func=lambda v: t("charts.none_opt", lang) if v == none_sentinel else v,
            )
            color_col = None if color_choice == none_sentinel else color_choice
        elif chart_type == "Box Plot":
            y_opts = numeric_cols if numeric_cols else all_cols
            y_col = st.selectbox(t("charts.numeric_val_y", lang), options=y_opts)
            x_choice = st.selectbox(
                t("charts.group_cat_x_opt", lang),
                options=[none_sentinel] + all_cols,
                format_func=lambda v: t("charts.none_opt", lang) if v == none_sentinel else v,
            )
            x_col = None if x_choice == none_sentinel else x_choice
            color_choice = st.selectbox(
                t("charts.color_by_opt", lang),
                options=[none_sentinel] + all_cols,
                format_func=lambda v: t("charts.none_opt", lang) if v == none_sentinel else v,
            )
            color_col = None if color_choice == none_sentinel else color_choice
        elif chart_type == "Bar Chart":
            x_col = st.selectbox(t("charts.cat_x_axis", lang), options=all_cols)
            y_choice = st.selectbox(
                t("charts.val_y_axis_opt", lang),
                options=[auto_count_sentinel] + (numeric_cols or all_cols),
                format_func=lambda v: t("charts.count_auto", lang) if v == auto_count_sentinel else v,
            )
            y_col = None if y_choice == auto_count_sentinel else y_choice
            color_choice = st.selectbox(
                t("charts.group_color_opt", lang),
                options=[none_sentinel] + all_cols,
                format_func=lambda v: t("charts.none_opt", lang) if v == none_sentinel else v,
            )
            color_col = None if color_choice == none_sentinel else color_choice
            if color_col:
                barmode = st.radio(
                    t("charts.barmode", lang),
                    options=["group", "stack"],
                    format_func=lambda m: t("charts.barmode_group" if m == "group" else "charts.barmode_stack", lang),
                    horizontal=True,
                )
        else:
            x_col = st.selectbox(t("charts.x_axis_col", lang), options=all_cols, index=0)
            default_y_idx = 0
            if numeric_cols:
                y_opts = numeric_cols
                if x_col in y_opts and len(y_opts) > 1:
                    default_y_idx = 1 if y_opts[0] == x_col else 0
            else:
                y_opts = all_cols
                default_y_idx = 1 if len(all_cols) > 1 else 0
            y_col = st.selectbox(t("charts.y_axis_col", lang), options=y_opts, index=default_y_idx)
            color_choice = st.selectbox(
                t("charts.color_by_opt", lang),
                options=[none_sentinel] + all_cols,
                format_func=lambda v: t("charts.none_opt", lang) if v == none_sentinel else v,
            )
            color_col = None if color_choice == none_sentinel else color_choice
            if chart_type == "Scatter Plot":
                show_trendline = st.checkbox(t("charts.trendline_chk", lang), value=True)

        localized_ct = translate_chart_type(chart_type, lang)
        if chart_type == "Correlation Heatmap":
            default_title = t("charts.default_heatmap_title", lang)
        elif x_col and y_col:
            default_title = t("charts.default_vs_title", lang, y=y_col, x=x_col)
        else:
            default_title = t(
                "charts.default_single_title",
                lang,
                chart_type=localized_ct,
                col=x_col or y_col or t("charts.default_dist_label", lang),
            )
        chart_title = st.text_input(t("charts.chart_title", lang), value=default_title)

        with st.expander(t("charts.overrides_heading", lang), expanded=False):
            x_label = st.text_input(t("charts.x_label_override", lang), value="")
            y_label = st.text_input(t("charts.y_label_override", lang), value="")
            caption = st.text_area(t("charts.pdf_caption", lang), value="", height=70)

    chart_cfg = ChartConfig(
        chart_id=str(uuid.uuid4())[:8],
        chart_type=chart_type,
        title=chart_title.strip() or default_title,
        x_col=x_col,
        y_col=y_col,
        color_col=color_col,
        x_label=x_label,
        y_label=y_label,
        theme=theme_name,
        barmode=barmode,
        show_trendline=show_trendline,
        nbins=nbins,
        caption=caption,
    )

    with preview_col:
        try:
            fig = build_plotly_figure(active_df, chart_cfg, lang=lang)
            st.plotly_chart(fig, use_container_width=True, theme=None)

            act1, act2 = st.columns(2)
            queue: list[ChartConfig] = st.session_state["report_queue"]
            queue_full = len(queue) >= MAX_REPORT_CHARTS

            if act1.button(
                t("charts.add_to_report_btn", lang, count=len(queue), max_count=MAX_REPORT_CHARTS),
                type="primary",
                use_container_width=True,
                disabled=queue_full,
            ):
                queue.append(chart_cfg)
                st.session_state["generated_pdf_bytes"] = None
                st.toast(t("charts.added_toast", lang, title=chart_cfg.title))
                st.rerun()

            if queue_full:
                st.warning(t("charts.queue_full_warn", lang, max_count=MAX_REPORT_CHARTS))

            png_bytes, _engine = render_chart_png(active_df, chart_cfg, fig=fig, lang=lang)
            safe_slug = "".join(c if c.isalnum() or c in "-_" else "_" for c in chart_cfg.title.lower())[:40]
            act2.download_button(
                t("charts.download_png_btn", lang),
                data=png_bytes,
                file_name=f"{safe_slug or 'chart'}.png",
                mime="image/png",
                use_container_width=True,
            )
        except Exception as exc:
            st.error(t("charts.build_error", lang, error=str(exc)))


def render_export_tab(active_df: pd.DataFrame, lang: str) -> None:
    """Render Export tab for CSV/XLSX downloads and A4 PDF report compilation."""
    meta = st.session_state["dataset_meta"] or {}
    source_filename = str(meta.get("filename", "dataset.csv"))
    stem = Path(source_filename).stem
    is_cleaned = bool(st.session_state["is_cleaned"])
    data_label = t("export.data_cleaned" if is_cleaned else "export.data_raw", lang)
    slug_suffix = "cleaned" if is_cleaned else "raw"

    st.subheader(t("export.section_data", lang, status=data_label))
    d1, d2, _ = st.columns([1, 1, 2])
    d1.download_button(
        t("export.download_csv", lang),
        data=export_csv_bytes(active_df),
        file_name=f"{stem}_{slug_suffix}.csv",
        mime="text/csv",
        use_container_width=True,
    )
    d2.download_button(
        t("export.download_xlsx", lang),
        data=export_excel_bytes(active_df),
        file_name=f"{stem}_{slug_suffix}.xlsx",
        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        use_container_width=True,
    )

    st.subheader(t("export.section_pdf", lang))

    r1, r2 = st.columns(2)
    st.session_state["report_title"] = r1.text_input(
        t("export.report_title", lang),
        value=st.session_state["report_title"],
    )
    st.session_state["report_subtitle"] = r2.text_input(
        t("export.report_subtitle", lang),
        value=st.session_state["report_subtitle"],
        placeholder=t("export.report_subtitle_placeholder", lang),
    )

    queue: list[ChartConfig] = st.session_state["report_queue"]
    st.markdown(f"**{t('export.queue_heading', lang, count=len(queue), max_count=MAX_REPORT_CHARTS)}**")

    if not queue:
        st.info(t("export.queue_empty", lang))
    else:
        for idx, item in enumerate(list(queue)):
            with st.container(border=True):
                info_col, btn_up, btn_dn, btn_rm = st.columns([4.2, 1.1, 1.2, 1.0])
                ct_label = translate_chart_type(item.chart_type, lang)
                th_label = translate_theme_name(item.theme, lang)
                info_col.markdown(
                    f"**{idx + 1}. {item.title}**  \n"
                    f"`{ct_label}` · {t('export.theme_label', lang)}: `{th_label}`"
                )
                if item.caption:
                    info_col.caption(item.caption)

                if btn_up.button(
                    t("export.move_up", lang),
                    key=f"up_{item.chart_id}",
                    disabled=idx == 0,
                    use_container_width=True,
                ):
                    queue[idx - 1], queue[idx] = queue[idx], queue[idx - 1]
                    st.session_state["generated_pdf_bytes"] = None
                    st.rerun()
                if btn_dn.button(
                    t("export.move_down", lang),
                    key=f"dn_{item.chart_id}",
                    disabled=idx == len(queue) - 1,
                    use_container_width=True,
                ):
                    queue[idx + 1], queue[idx] = queue[idx], queue[idx + 1]
                    st.session_state["generated_pdf_bytes"] = None
                    st.rerun()
                if btn_rm.button(
                    t("export.remove_btn", lang),
                    key=f"rm_{item.chart_id}",
                    use_container_width=True,
                ):
                    queue.pop(idx)
                    st.session_state["generated_pdf_bytes"] = None
                    st.rerun()

        if st.button(t("export.clear_all_btn", lang)):
            st.session_state["report_queue"] = []
            st.session_state["generated_pdf_bytes"] = None
            st.rerun()

    gen_col, dl_col, _ = st.columns([1.2, 1.2, 1.6])
    if gen_col.button(t("export.generate_pdf_btn", lang), type="primary", use_container_width=True):
        with st.spinner(t("export.generating_spinner", lang)):
            try:
                pdf_bytes, engines = generate_pdf_report(
                    df=active_df,
                    report_title=st.session_state["report_title"],
                    source_filename=source_filename,
                    cleaning_log=st.session_state["cleaning_log"],
                    queued_charts=queue,
                    report_subtitle=st.session_state["report_subtitle"],
                    lang=lang,
                )
                st.session_state["generated_pdf_bytes"] = pdf_bytes
                st.session_state["generated_pdf_engines"] = engines
                st.toast(t("export.generated_success", lang, size_kb=len(pdf_bytes) / 1024))
            except Exception as exc:
                st.error(t("export.generate_error", lang, error=str(exc)))

    if st.session_state["generated_pdf_bytes"] is not None:
        pdf_data: bytes = st.session_state["generated_pdf_bytes"]
        engines_used = st.session_state.get("generated_pdf_engines") or []
        if engines_used:
            st.caption(t("export.generated_engines", lang, engines=", ".join(engines_used)))
        dl_col.download_button(
            t("export.download_pdf_btn", lang),
            data=pdf_data,
            file_name=f"{stem}_report.pdf",
            mime="application/pdf",
            use_container_width=True,
        )


def main() -> None:
    """Main Streamlit entry point."""
    init_session_state()
    _inject_styles(st.session_state.get("ui_theme", "light"))
    lang = render_sidebar()

    raw_df: pd.DataFrame | None = st.session_state["raw_df"]
    if raw_df is None:
        render_empty_state(lang)
        return

    active_df = get_active_df()
    assert active_df is not None

    tab1, tab2, tab3, tab4 = st.tabs(
        [
            t("tabs.overview", lang),
            t("tabs.clean", lang),
            t("tabs.charts", lang),
            t("tabs.export", lang),
        ]
    )

    with tab1:
        render_overview_tab(raw_df, lang)
    with tab2:
        render_clean_tab(raw_df, lang)
    with tab3:
        render_chart_studio_tab(active_df, lang)
    with tab4:
        render_export_tab(active_df, lang)


if __name__ == "__main__":
    main()
