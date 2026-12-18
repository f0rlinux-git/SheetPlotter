"""CSV, Excel, and automated multi-page A4 PDF report exporters."""

from __future__ import annotations

import io
from datetime import datetime
from pathlib import Path
from typing import Any

import matplotlib
import pandas as pd
from fpdf import FPDF
from openpyxl.styles import Font, PatternFill
from openpyxl.utils import get_column_letter

from core.cleaner import analyze_dataframe
from core.i18n import t, translate_chart_type, translate_theme_name
from core.plotter import ChartConfig, render_chart_png

_CHAR_REPLACEMENTS: dict[str, str] = {
    "ş": "s",
    "Ş": "S",
    "ğ": "g",
    "Ğ": "G",
    "ı": "i",
    "İ": "I",
    "ö": "o",
    "Ö": "O",
    "ü": "u",
    "Ü": "U",
    "ç": "c",
    "Ç": "C",
    "—": "-",
    "–": "-",
    "…": "...",
    "‘": "'",
    "’": "'",
    "“": '"',
    "”": '"',
    "•": "*",
    "°": " deg",
    "±": "+/-",
    "μ": "u",
    "µ": "u",
    "²": "^2",
    "³": "^3",
    "×": "x",
    "→": "->",
    "≥": ">=",
    "≤": "<=",
}


def sanitize_latin1(text: Any) -> str:
    """Sanitize arbitrary text for fpdf2 core fonts (Latin-1 safe)."""
    if text is None:
        return ""
    out = str(text)
    for src, dst in _CHAR_REPLACEMENTS.items():
        out = out.replace(src, dst)
    return out.encode("latin-1", errors="replace").decode("latin-1")


def export_csv_bytes(df: pd.DataFrame) -> bytes:
    """Serialize a dataframe as UTF-8-SIG CSV bytes."""
    return df.to_csv(index=False).encode("utf-8-sig")


def export_excel_bytes(df: pd.DataFrame, sheet_name: str = "Cleaned_Data") -> bytes:
    """Serialize a dataframe as a formatted .xlsx workbook in memory."""
    buf = io.BytesIO()
    with pd.ExcelWriter(buf, engine="openpyxl") as writer:
        df.to_excel(writer, index=False, sheet_name=sheet_name[:31])
        ws = writer.sheets[sheet_name[:31]]
        header_fill = PatternFill(start_color="F1F5F9", end_color="F1F5F9", fill_type="solid")
        header_font = Font(bold=True, color="0F172A")

        for col_idx, col_name in enumerate(df.columns, start=1):
            cell = ws.cell(row=1, column=col_idx)
            cell.fill = header_fill
            cell.font = header_font

            series_sample = df[col_name].dropna().astype(str).head(50)
            max_len = max([len(str(col_name))] + [len(val) for val in series_sample])
            ws.column_dimensions[get_column_letter(col_idx)].width = min(max(max_len + 4, 10), 42)

    buf.seek(0)
    return buf.getvalue()


class SheetPlotterPDF(FPDF):
    """Custom A4 FPDF document with Unicode TrueType font support and running header/footer."""

    def __init__(self, report_title: str, generated_at: str, lang: str = "en") -> None:
        super().__init__(orientation="P", unit="mm", format="A4")
        self.lang = lang
        self.font_family_name = "Helvetica"
        self.unicode_enabled = False
        self._register_unicode_fonts()

        self.report_title_text = self._safe_text(report_title)
        self.generated_at_text = self._safe_text(generated_at)
        self.set_auto_page_break(auto=True, margin=16)
        self.alias_nb_pages()

    def _register_unicode_fonts(self) -> None:
        """Register Matplotlib's bundled DejaVuSans TrueType fonts if available."""
        try:
            ttf_dir = Path(matplotlib.get_data_path()) / "fonts" / "ttf"
            regular = ttf_dir / "DejaVuSans.ttf"
            bold = ttf_dir / "DejaVuSans-Bold.ttf"
            italic = ttf_dir / "DejaVuSans-Oblique.ttf"
            if regular.exists() and bold.exists() and italic.exists():
                self.add_font("DejaVuSans", "", str(regular))
                self.add_font("DejaVuSans", "B", str(bold))
                self.add_font("DejaVuSans", "I", str(italic))
                self.font_family_name = "DejaVuSans"
                self.unicode_enabled = True
        except Exception:
            self.font_family_name = "Helvetica"
            self.unicode_enabled = False

    def _safe_text(self, text: Any) -> str:
        """Return native Unicode string when TTF is loaded, else Latin-1 sanitized text."""
        if text is None:
            return ""
        if self.unicode_enabled:
            return str(text)
        return sanitize_latin1(text)

    def header(self) -> None:
        """Render subtle running header on pages after the cover page."""
        if self.page_no() == 1:
            return
        self.set_y(8)
        self.set_font(self.font_family_name, "B", 8)
        self.set_text_color(100, 116, 139)
        self.cell(90, 5, self._safe_text(t("exporter.running_header", lang=self.lang)), align="L")
        self.set_font(self.font_family_name, "", 8)
        self.cell(90, 5, self.report_title_text[:60], align="R", new_x="LMARGIN", new_y="NEXT")
        self.set_draw_color(226, 232, 240)
        self.line(15, 14, 195, 14)
        self.set_y(18)

    def footer(self) -> None:
        """Render page number and timestamp footer on every page."""
        self.set_y(-12)
        self.set_draw_color(226, 232, 240)
        self.line(15, self.get_y() - 1, 195, self.get_y() - 1)
        self.set_font(self.font_family_name, "", 8)
        self.set_text_color(100, 116, 139)
        self.cell(
            90,
            6,
            self._safe_text(t("exporter.footer_generated", lang=self.lang, timestamp=self.generated_at_text)),
            align="L",
        )
        self.cell(
            90,
            6,
            self._safe_text(t("exporter.footer_page", lang=self.lang, page=self.page_no(), nb="{nb}")),
            align="R",
        )


def _draw_section_heading(pdf: SheetPlotterPDF, title: str) -> None:
    """Draw a styled section heading with accent bar."""
    if pdf.get_y() > 255:
        pdf.add_page()
    pdf.ln(3)
    y_pos = pdf.get_y()
    pdf.set_fill_color(20, 38, 74)
    pdf.rect(15, y_pos, 2.5, 6.5, style="F")
    pdf.set_x(20)
    pdf.set_font(pdf.font_family_name, "B", 12)
    pdf.set_text_color(15, 23, 42)
    pdf.cell(0, 7, pdf._safe_text(title), new_x="LMARGIN", new_y="NEXT")
    pdf.ln(2)


def generate_pdf_report(
    df: pd.DataFrame,
    report_title: str,
    source_filename: str,
    cleaning_log: list[str],
    queued_charts: list[ChartConfig],
    report_subtitle: str = "",
    lang: str = "en",
) -> tuple[bytes, list[str]]:
    """Build a multi-page A4 PDF report and return (pdf_bytes, engines_used)."""
    generated_at = datetime.now().strftime("%Y-%m-%d %H:%M")
    title_text = report_title.strip() or t("exporter.default_title", lang=lang)
    pdf = SheetPlotterPDF(title_text, generated_at, lang=lang)
    pdf.set_left_margin(15)
    pdf.set_right_margin(15)
    pdf.add_page()

    # Cover Header Banner
    pdf.set_fill_color(20, 38, 74)
    banner_height = 38 if report_subtitle.strip() else 32
    pdf.rect(15, 14, 180, banner_height, style="F")
    pdf.set_xy(21, 19)
    pdf.set_font(pdf.font_family_name, "B", 16)
    pdf.set_text_color(255, 255, 255)
    pdf.multi_cell(168, 7.5, pdf._safe_text(title_text))

    if report_subtitle.strip():
        pdf.set_x(21)
        pdf.set_font(pdf.font_family_name, "", 10)
        pdf.set_text_color(203, 213, 225)
        pdf.cell(168, 6, pdf._safe_text(report_subtitle.strip()[:95]), new_x="LMARGIN", new_y="NEXT")

    pdf.set_y(14 + banner_height + 4)

    # Metadata Strip
    health = analyze_dataframe(df)
    pdf.set_fill_color(248, 250, 252)
    pdf.set_draw_color(226, 232, 240)
    pdf.rect(15, pdf.get_y(), 180, 14, style="DF")
    meta_y = pdf.get_y() + 2.5
    pdf.set_xy(19, meta_y)
    pdf.set_font(pdf.font_family_name, "B", 8.5)
    pdf.set_text_color(71, 85, 105)
    pdf.cell(86, 4.5, pdf._safe_text(t("exporter.meta_source", lang=lang, filename=source_filename[:45])))
    pdf.cell(
        86,
        4.5,
        pdf._safe_text(t("exporter.meta_generated", lang=lang, timestamp=generated_at)),
        align="R",
        new_x="LMARGIN",
        new_y="NEXT",
    )
    pdf.set_x(19)
    pdf.set_font(pdf.font_family_name, "", 8.5)
    pdf.cell(
        86,
        4.5,
        pdf._safe_text(
            t(
                "exporter.meta_dimensions",
                lang=lang,
                rows=health.row_count,
                cols=health.col_count,
                memory=health.memory_human,
            )
        ),
    )
    pdf.cell(
        86,
        4.5,
        pdf._safe_text(
            t(
                "exporter.meta_missing",
                lang=lang,
                missing=health.missing_cells,
                duplicates=health.duplicate_rows,
                charts=len(queued_charts),
            )
        ),
        align="R",
        new_x="LMARGIN",
        new_y="NEXT",
    )
    pdf.set_y(meta_y + 13.5)

    # Section 1: Executive Summary & Descriptive Stats
    _draw_section_heading(pdf, t("exporter.sec1_heading", lang=lang))

    numeric_cols = df.select_dtypes(include="number").columns.tolist()
    if numeric_cols:
        col_widths = [48, 18, 23, 22, 23, 23, 23]
        headers = [
            t("exporter.col_column", lang=lang),
            t("exporter.col_count", lang=lang),
            t("exporter.col_mean", lang=lang),
            t("exporter.col_std", lang=lang),
            t("exporter.col_min", lang=lang),
            t("exporter.col_median", lang=lang),
            t("exporter.col_max", lang=lang),
        ]

        pdf.set_fill_color(20, 38, 74)
        pdf.set_text_color(255, 255, 255)
        pdf.set_font(pdf.font_family_name, "B", 8.5)
        for idx_h, (w, h) in enumerate(zip(col_widths, headers)):
            align = "L" if idx_h == 0 else "R"
            pdf.cell(w, 7, pdf._safe_text(h), border=0, align=align, fill=True)
        pdf.ln()

        pdf.set_font(pdf.font_family_name, "", 8.5)
        for row_idx, col in enumerate(numeric_cols[:20]):
            s = df[col].dropna()
            if row_idx % 2 == 1:
                pdf.set_fill_color(248, 250, 252)
                fill = True
            else:
                fill = False

            pdf.set_text_color(15, 23, 42)
            col_label = pdf._safe_text(str(col))[:24]
            if s.empty:
                vals = ["0", "-", "-", "-", "-", "-"]
            else:
                vals = [
                    f"{len(s):,}",
                    f"{s.mean():.3g}",
                    f"{s.std():.3g}" if len(s) > 1 else "0",
                    f"{s.min():.3g}",
                    f"{s.median():.3g}",
                    f"{s.max():.3g}",
                ]

            pdf.cell(col_widths[0], 6.5, col_label, border="B", align="L", fill=fill)
            for w, v in zip(col_widths[1:], vals):
                pdf.cell(w, 6.5, pdf._safe_text(v), border="B", align="R", fill=fill)
            pdf.ln()
    else:
        pdf.set_font(pdf.font_family_name, "I", 9.5)
        pdf.set_text_color(100, 116, 139)
        pdf.multi_cell(0, 5.5, pdf._safe_text(t("exporter.no_numeric_cols", lang=lang)))

    # Section 2: Data Cleaning Audit Log
    _draw_section_heading(pdf, t("exporter.sec2_heading", lang=lang))
    entries = cleaning_log if cleaning_log else [t("exporter.no_cleaning_log", lang=lang)]
    pdf.set_font(pdf.font_family_name, "", 9.5)
    pdf.set_text_color(30, 41, 59)
    for entry in entries:
        pdf.set_x(18)
        pdf.multi_cell(174, 5.5, pdf._safe_text(f"• {entry}"))

    # Section 3: Analytical Visualizations
    engines_used: list[str] = []
    if queued_charts:
        _draw_section_heading(pdf, t("exporter.sec3_heading", lang=lang))
        for idx, chart_cfg in enumerate(queued_charts, start=1):
            png_bytes, engine = render_chart_png(df, chart_cfg, lang=lang)
            engines_used.append(engine)

            needed_height = 112.0 if chart_cfg.caption.strip() else 104.0
            if pdf.get_y() + needed_height > 276.0:
                pdf.add_page()

            pdf.set_font(pdf.font_family_name, "B", 10.5)
            pdf.set_text_color(15, 23, 42)
            pdf.cell(
                0,
                6.5,
                pdf._safe_text(t("exporter.figure_prefix", lang=lang, idx=idx, title=chart_cfg.title)),
                new_x="LMARGIN",
                new_y="NEXT",
            )
            pdf.set_font(pdf.font_family_name, "", 8)
            pdf.set_text_color(100, 116, 139)
            pdf.cell(
                0,
                4.5,
                pdf._safe_text(
                    t(
                        "exporter.figure_meta",
                        lang=lang,
                        chart_type=translate_chart_type(chart_cfg.chart_type, lang=lang),
                        theme=translate_theme_name(chart_cfg.theme, lang=lang),
                    )
                ),
                new_x="LMARGIN",
                new_y="NEXT",
            )
            pdf.ln(1.5)

            img_y = pdf.get_y()
            pdf.image(io.BytesIO(png_bytes), x=15, y=img_y, w=180)
            pdf.set_y(img_y + 96)

            if chart_cfg.caption.strip():
                pdf.set_font(pdf.font_family_name, "I", 8.5)
                pdf.set_text_color(71, 85, 105)
                pdf.multi_cell(
                    180,
                    4.5,
                    pdf._safe_text(t("exporter.note_prefix", lang=lang, caption=chart_cfg.caption.strip())),
                )

            pdf.ln(5)

    return bytes(pdf.output()), engines_used
