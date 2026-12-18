"""Automated data health analysis and cleaning pipeline for tabular datasets."""

from __future__ import annotations

import re
import warnings
from dataclasses import dataclass

import numpy as np
import pandas as pd

from core.i18n import t

MISSING_STRATEGIES: tuple[str, ...] = (
    "Fill numeric with Median",
    "Fill numeric with Mean",
    "Fill with 0",
    "Drop rows",
    "Keep as is",
)

_NUMERIC_EU_SIMPLE_RE = re.compile(r"^[+-]?\d+,\d+$")
_NUMERIC_EU_THOUSANDS_RE = re.compile(r"^[+-]?\d{1,3}(\.\d{3})+,\d+$")
_NUMERIC_US_THOUSANDS_RE = re.compile(r"^[+-]?\d{1,3}(,\d{3})+(\.\d+)?$")
_PURE_NUMBER_RE = re.compile(r"^[+-]?\d+([.,]\d+)?$")
_DATE_HINT_RE = re.compile(
    r"([-/:.]|jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)",
    re.IGNORECASE,
)


@dataclass
class DataHealthSummary:
    """Summary metrics and per-column profile for a dataframe."""

    row_count: int
    col_count: int
    missing_cells: int
    missing_pct: float
    duplicate_rows: int
    memory_bytes: int
    memory_human: str
    column_profile: pd.DataFrame


@dataclass
class CleaningConfig:
    """User-configurable data cleaning options."""

    trim_whitespace: bool = True
    remove_duplicates: bool = True
    auto_parse_types: bool = True
    missing_strategy: str = "Fill numeric with Median"


def format_bytes(num_bytes: int) -> str:
    """Format a byte count into a human-readable string."""
    size = float(max(0, num_bytes))
    for unit in ("B", "KB", "MB", "GB"):
        if size < 1024.0 or unit == "GB":
            return f"{size:.1f} {unit}" if unit != "B" else f"{int(size)} B"
        size /= 1024.0
    return f"{size:.1f} GB"


def _is_text_series(series: pd.Series) -> bool:
    """Return True if the series holds string/object text values."""
    if pd.api.types.is_bool_dtype(series):
        return False
    if pd.api.types.is_numeric_dtype(series):
        return False
    if pd.api.types.is_datetime64_any_dtype(series):
        return False
    if isinstance(series.dtype, pd.CategoricalDtype):
        return False
    return pd.api.types.is_string_dtype(series) or pd.api.types.is_object_dtype(series)


def analyze_dataframe(df: pd.DataFrame) -> DataHealthSummary:
    """Compute dataset health metrics and a per-column profile table."""
    row_count, col_count = df.shape
    total_cells = row_count * col_count
    missing_cells = int(df.isna().sum().sum())
    missing_pct = (missing_cells / total_cells * 100.0) if total_cells > 0 else 0.0
    duplicate_rows = int(df.duplicated().sum()) if row_count > 0 else 0
    memory_bytes = int(df.memory_usage(deep=True).sum())

    profile_rows: list[dict[str, object]] = []
    for col in df.columns:
        series = df[col]
        non_null = int(series.notna().sum())
        missing = int(series.isna().sum())
        col_missing_pct = round((missing / row_count * 100.0) if row_count > 0 else 0.0, 1)
        unique_count = int(series.nunique(dropna=True))

        non_null_vals = series.dropna()
        sample_val = repr(non_null_vals.iloc[0]) if not non_null_vals.empty else "—"
        if len(sample_val) > 36:
            sample_val = sample_val[:33] + "..."

        profile_rows.append(
            {
                "Column": str(col),
                "Dtype": str(series.dtype),
                "Non-Null": non_null,
                "Missing": missing,
                "Missing %": col_missing_pct,
                "Unique": unique_count,
                "Sample Value": sample_val,
            }
        )

    column_profile = pd.DataFrame(profile_rows)
    return DataHealthSummary(
        row_count=row_count,
        col_count=col_count,
        missing_cells=missing_cells,
        missing_pct=missing_pct,
        duplicate_rows=duplicate_rows,
        memory_bytes=memory_bytes,
        memory_human=format_bytes(memory_bytes),
        column_profile=column_profile,
    )


def _normalize_numeric_token(val: object) -> object:
    """Normalize a single string token for numeric parsing (supports comma decimals)."""
    if pd.isna(val):
        return np.nan
    text = str(val).strip()
    if not text:
        return np.nan

    if _NUMERIC_EU_THOUSANDS_RE.match(text):
        return text.replace(".", "").replace(",", ".")
    if _NUMERIC_EU_SIMPLE_RE.match(text):
        return text.replace(",", ".")
    if _NUMERIC_US_THOUSANDS_RE.match(text):
        return text.replace(",", "")
    return text


def _try_parse_numeric_series(series: pd.Series) -> tuple[pd.Series, bool]:
    """Attempt to convert a text series into a numeric series if >=75% of non-nulls parse."""
    non_null = series.dropna()
    if non_null.empty:
        return series, False

    normalized = series.map(_normalize_numeric_token)
    parsed = pd.to_numeric(normalized, errors="coerce")
    valid_count = int(parsed.notna().sum())
    if valid_count == 0:
        return series, False

    success_ratio = valid_count / len(non_null)
    if success_ratio >= 0.75:
        return parsed, True
    return series, False


def _try_parse_datetime_series(series: pd.Series) -> tuple[pd.Series, bool]:
    """Attempt to convert a text series into datetime if >=75% of non-nulls parse."""
    non_null = series.dropna()
    if non_null.empty:
        return series, False

    sample_strs = [str(v).strip() for v in non_null.head(30)]
    pure_num_count = sum(1 for s in sample_strs if _PURE_NUMBER_RE.match(s))
    if pure_num_count / len(sample_strs) > 0.5:
        return series, False

    date_hint_count = sum(1 for s in sample_strs if _DATE_HINT_RE.search(s))
    if date_hint_count / len(sample_strs) < 0.5:
        return series, False

    cleaned_text = series.map(lambda v: str(v).strip() if pd.notna(v) and str(v).strip() else np.nan)
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", UserWarning)
        try:
            parsed = pd.to_datetime(cleaned_text, format="mixed", errors="coerce")
        except Exception:
            try:
                parsed = pd.to_datetime(cleaned_text, errors="coerce")
            except Exception:
                return series, False

    valid_count = int(parsed.notna().sum())
    if valid_count == 0:
        return series, False

    if valid_count / len(non_null) >= 0.75:
        return parsed, True
    return series, False


def _deduplicate_columns(columns: list[str]) -> list[str]:
    """Ensure trimmed column names remain unique."""
    seen: dict[str, int] = {}
    result: list[str] = []
    for name in columns:
        if name not in seen:
            seen[name] = 0
            result.append(name)
        else:
            seen[name] += 1
            result.append(f"{name}_{seen[name]}")
    return result


def clean_dataframe(
    df: pd.DataFrame,
    config: CleaningConfig,
    lang: str = "en",
) -> tuple[pd.DataFrame, list[str]]:
    """Apply configured cleaning steps to a copy of df and return (cleaned_df, audit_log)."""
    cleaned = df.copy()
    log: list[str] = []

    if cleaned.columns.duplicated().any():
        cleaned.columns = _deduplicate_columns([str(c) for c in cleaned.columns])

    # 1. Trim whitespace in headers and string columns
    if config.trim_whitespace:
        orig_cols = [str(c) for c in cleaned.columns]
        stripped_cols = [c.strip() for c in orig_cols]
        trimmed_header_count = sum(1 for a, b in zip(orig_cols, stripped_cols) if a != b)
        if trimmed_header_count > 0:
            cleaned.columns = _deduplicate_columns(stripped_cols)
            log.append(t("cleaner.trimmed_headers", lang=lang, count=trimmed_header_count))

        trimmed_cells = 0
        blank_to_na = 0
        for col in cleaned.columns:
            series = cleaned[col]
            if not _is_text_series(series):
                continue
            non_null_mask = series.notna()
            as_str = series[non_null_mask].astype(str)
            stripped = as_str.str.strip()
            changed_mask = as_str != stripped
            trimmed_cells += int(changed_mask.sum())

            empty_mask = stripped == ""
            blank_to_na += int(empty_mask.sum())

            updated = series.astype(object).copy()
            stripped_vals = stripped.where(~empty_mask, other=np.nan)
            updated.loc[non_null_mask] = stripped_vals
            cleaned[col] = updated

        if trimmed_cells > 0:
            log.append(t("cleaner.trimmed_cells", lang=lang, count=trimmed_cells))
        if blank_to_na > 0:
            log.append(t("cleaner.blank_to_na", lang=lang, count=blank_to_na))

    # 2. Auto-parse numeric-string and date-like columns
    if config.auto_parse_types:
        for col in cleaned.columns:
            series = cleaned[col]
            if not _is_text_series(series):
                continue

            parsed_num, is_num = _try_parse_numeric_series(series)
            if is_num:
                cleaned[col] = parsed_num
                log.append(t("cleaner.parsed_numeric", lang=lang, col=col, dtype=parsed_num.dtype))
                continue

            parsed_dt, is_dt = _try_parse_datetime_series(series)
            if is_dt:
                cleaned[col] = parsed_dt
                log.append(t("cleaner.parsed_datetime", lang=lang, col=col, dtype=parsed_dt.dtype))

    # 3. Remove exact duplicate rows
    if config.remove_duplicates:
        dup_count = int(cleaned.duplicated().sum())
        if dup_count > 0:
            cleaned = cleaned.drop_duplicates().reset_index(drop=True)
            log.append(t("cleaner.removed_duplicates", lang=lang, count=dup_count))

    # 4. Handle missing values
    strategy = config.missing_strategy
    if strategy == "Drop rows":
        before_rows = len(cleaned)
        cleaned = cleaned.dropna().reset_index(drop=True)
        dropped = before_rows - len(cleaned)
        if dropped > 0:
            log.append(t("cleaner.dropped_rows", lang=lang, count=dropped))
    elif strategy in {"Fill numeric with Median", "Fill numeric with Mean", "Fill with 0"}:
        numeric_cols = cleaned.select_dtypes(include="number").columns.tolist()
        for col in numeric_cols:
            missing_count = int(cleaned[col].isna().sum())
            if missing_count == 0:
                continue
            if strategy == "Fill numeric with Median":
                fill_val = float(cleaned[col].median())
                label = t("cleaner.median_label", lang=lang, val=fill_val)
            elif strategy == "Fill numeric with Mean":
                fill_val = float(cleaned[col].mean())
                label = t("cleaner.mean_label", lang=lang, val=fill_val)
            else:
                fill_val = 0.0
                label = t("cleaner.zero_label", lang=lang)

            if np.isnan(fill_val):
                continue
            if pd.api.types.is_integer_dtype(cleaned[col]) and not float(fill_val).is_integer():
                cleaned[col] = cleaned[col].astype(float).fillna(fill_val)
            else:
                cleaned[col] = cleaned[col].fillna(fill_val)
            log.append(t("cleaner.filled_missing", lang=lang, count=missing_count, col=col, label=label))

    if not log:
        log.append(t("cleaner.no_changes", lang=lang))

    return cleaned, log
