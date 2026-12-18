"""Data ingestion utilities for CSV and Excel files with encoding/delimiter detection."""

from __future__ import annotations

import csv
import io
import re
import statistics
from dataclasses import dataclass, field
from pathlib import Path

import openpyxl
import pandas as pd

CANDIDATE_ENCODINGS: tuple[str, ...] = ("utf-8-sig", "utf-8", "cp1254", "latin-1")
CANDIDATE_DELIMITERS: tuple[str, ...] = (",", ";", "\t")


@dataclass
class LoadedDataset:
    """Container for a loaded dataframe and its ingestion metadata."""

    df: pd.DataFrame
    filename: str
    file_type: str
    encoding: str | None = None
    delimiter: str | None = None
    sheet_name: str | None = None
    available_sheets: list[str] = field(default_factory=list)


def detect_encoding(raw_bytes: bytes) -> str:
    """Detect the first compatible text encoding from common CSV encodings."""
    for encoding in CANDIDATE_ENCODINGS:
        try:
            raw_bytes.decode(encoding)
            return encoding
        except UnicodeDecodeError:
            continue
    return "latin-1"


def detect_delimiter(text_sample: str) -> str:
    """Auto-detect CSV delimiter among comma, semicolon, and tab."""
    lines = [line for line in text_sample.splitlines()[:20] if line.strip()]
    if not lines:
        return ","

    sample_block = "\n".join(lines)
    sniffer_delim: str | None = None
    try:
        dialect = csv.Sniffer().sniff(sample_block, delimiters="".join(CANDIDATE_DELIMITERS))
        if dialect.delimiter in CANDIDATE_DELIMITERS:
            sniffer_delim = dialect.delimiter
    except csv.Error:
        sniffer_delim = None

    best_delim = ","
    best_score = (-1.0, 0.0)
    for delim in CANDIDATE_DELIMITERS:
        counts: list[int] = []
        for line in lines[:15]:
            try:
                parsed = next(csv.reader([line], delimiter=delim))
                counts.append(len(parsed))
            except csv.Error:
                counts.append(1)

        median_cols = statistics.median(counts) if counts else 1.0
        if median_cols <= 1:
            continue

        variance = statistics.pvariance(counts) if len(counts) > 1 else 0.0
        consistency = 1.0 / (1.0 + variance)
        bonus = 0.05 if delim == sniffer_delim else 0.0
        score = (consistency + bonus, float(median_cols))
        if score > best_score:
            best_score = score
            best_delim = delim

    if best_score[0] < 0 and sniffer_delim is not None:
        return sniffer_delim
    return best_delim


_HYPERLINK_RE = re.compile(
    r'^\s*=\s*HYPERLINK\s*\(\s*"((?:[^"]|"")*)"\s*(?:[,;]\s*"((?:[^"]|"")*)"\s*)?\)\s*$',
    re.IGNORECASE,
)


def _extract_hyperlink_label(formula: object) -> str | None:
    """Extract display label (or URL fallback) from an Excel =HYPERLINK() formula."""
    if not isinstance(formula, str):
        return None
    match = _HYPERLINK_RE.match(formula)
    if not match:
        return None
    url = match.group(1).replace('""', '"').strip()
    label = match.group(2).replace('""', '"').strip() if match.group(2) is not None else ""
    return label or url or None


def _patch_xlsx_hyperlinks(raw_bytes: bytes, sheet_name: str, df: pd.DataFrame) -> pd.DataFrame:
    """Populate NaN cells in df where .xlsx contains =HYPERLINK() formulas without cached values."""
    wb_data = openpyxl.load_workbook(io.BytesIO(raw_bytes), data_only=True, read_only=True)
    wb_formula = openpyxl.load_workbook(io.BytesIO(raw_bytes), data_only=False, read_only=True)
    try:
        if sheet_name not in wb_data.sheetnames or sheet_name not in wb_formula.sheetnames:
            return df
        ws_data = wb_data[sheet_name]
        ws_formula = wb_formula[sheet_name]

        patched = df.copy()
        new_columns = list(patched.columns)
        header_changed = False

        for row_idx, (data_row, formula_row) in enumerate(
            zip(ws_data.iter_rows(values_only=True), ws_formula.iter_rows(values_only=True)),
            start=1,
        ):
            for col_idx, (data_val, formula_val) in enumerate(zip(data_row, formula_row)):
                if data_val is not None:
                    continue
                label = _extract_hyperlink_label(formula_val)
                if label is None:
                    continue
                if row_idx == 1:
                    if col_idx < len(new_columns):
                        new_columns[col_idx] = label
                        header_changed = True
                else:
                    df_row = row_idx - 2
                    if 0 <= df_row < len(patched) and col_idx < len(patched.columns):
                        if pd.isna(patched.iat[df_row, col_idx]):
                            col_key = patched.columns[col_idx]
                            if not pd.api.types.is_object_dtype(patched[col_key]):
                                patched[col_key] = patched[col_key].astype(object)
                            patched.iat[df_row, col_idx] = label

        if header_changed:
            patched.columns = new_columns
        return patched
    finally:
        wb_data.close()
        wb_formula.close()


def _excel_engine_for_ext(ext: str) -> str:
    """Return the pandas Excel engine name for the given file extension."""
    if ext == ".xlsx":
        return "openpyxl"
    if ext == ".xls":
        return "xlrd"
    raise ValueError(f"Unsupported Excel extension: {ext}")


def get_excel_sheet_names(raw_bytes: bytes, filename: str) -> list[str]:
    """Return all sheet names in an uploaded Excel workbook."""
    if not raw_bytes:
        raise ValueError("Uploaded file is empty.")
    ext = Path(filename).suffix.lower()
    engine = _excel_engine_for_ext(ext)
    with pd.ExcelFile(io.BytesIO(raw_bytes), engine=engine) as xls:
        return list(xls.sheet_names)


def load_uploaded_file(
    raw_bytes: bytes,
    filename: str,
    sheet_name: str | None = None,
) -> LoadedDataset:
    """Load an uploaded CSV or Excel file into a LoadedDataset."""
    if not raw_bytes:
        raise ValueError("Uploaded file is empty.")

    ext = Path(filename).suffix.lower()
    if ext == ".csv":
        encoding = detect_encoding(raw_bytes)
        decoded_text = raw_bytes.decode(encoding)
        delimiter = detect_delimiter(decoded_text[:8192])
        df = pd.read_csv(
            io.StringIO(decoded_text),
            sep=delimiter,
            keep_default_na=True,
            skipinitialspace=False,
        )
        return LoadedDataset(
            df=df,
            filename=filename,
            file_type="CSV",
            encoding=encoding,
            delimiter=delimiter,
        )

    if ext in {".xlsx", ".xls"}:
        engine = _excel_engine_for_ext(ext)
        with pd.ExcelFile(io.BytesIO(raw_bytes), engine=engine) as xls:
            sheets = list(xls.sheet_names)
            if not sheets:
                raise ValueError("The Excel workbook contains no sheets.")
            target_sheet = sheet_name if sheet_name in sheets else sheets[0]
            df = xls.parse(sheet_name=target_sheet)
        if ext == ".xlsx":
            df = _patch_xlsx_hyperlinks(raw_bytes, target_sheet, df)
        return LoadedDataset(
            df=df,
            filename=filename,
            file_type="Excel",
            sheet_name=target_sheet,
            available_sheets=sheets,
        )

    raise ValueError(
        f"Unsupported file format '{ext or 'unknown'}'. Please upload a .csv, .xlsx, or .xls file."
    )
