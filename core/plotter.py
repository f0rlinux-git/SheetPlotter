"""Interactive Plotly chart builder and high-resolution PNG renderer with Matplotlib fallback."""

from __future__ import annotations

import io
from dataclasses import dataclass, field
from typing import Any

import matplotlib.dates as mdates
import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from matplotlib.backends.backend_agg import FigureCanvasAgg
from matplotlib.figure import Figure

from core.i18n import t, translate_chart_type

CHART_TYPES: tuple[str, ...] = (
    "Line Chart",
    "Bar Chart",
    "Scatter Plot",
    "Histogram",
    "Box Plot",
    "Correlation Heatmap",
)

THEME_NAMES: tuple[str, ...] = (
    "Publication Light",
    "Engineering Mono",
    "Modern Dark",
)

THEMES: dict[str, dict[str, Any]] = {
    "Publication Light": {
        "paper_bg": "#FFFFFF",
        "plot_bg": "#FFFFFF",
        "font_color": "#0F172A",
        "grid_color": "#E2E8F0",
        "axis_color": "#475569",
        "palette": ["#14264A", "#059669", "#D97706", "#DC2626", "#7C3AED", "#0891B2"],
        "heatmap_colorscale": "RdBu_r",
        "mpl_cmap": "coolwarm",
        "trendline_color": "#DC2626",
        "font_family": "DejaVu Sans, Arial, sans-serif",
    },
    "Engineering Mono": {
        "paper_bg": "#FAFAFA",
        "plot_bg": "#FFFFFF",
        "font_color": "#111827",
        "grid_color": "#D1D5DB",
        "axis_color": "#1F2937",
        "palette": ["#111827", "#DC2626", "#4B5563", "#9CA3AF", "#B91C1C", "#374151"],
        "heatmap_colorscale": "Greys",
        "mpl_cmap": "Greys",
        "trendline_color": "#DC2626",
        "font_family": "DejaVu Sans, Arial, sans-serif",
    },
    "Modern Dark": {
        "paper_bg": "#0F172A",
        "plot_bg": "#1E293B",
        "font_color": "#F1F5F9",
        "grid_color": "#334155",
        "axis_color": "#94A3B8",
        "palette": ["#38BDF8", "#34D399", "#FBBF24", "#F87171", "#A78BFA", "#2DD4BF"],
        "heatmap_colorscale": "Tealrose",
        "mpl_cmap": "coolwarm",
        "trendline_color": "#FBBF24",
        "font_family": "DejaVu Sans, Arial, sans-serif",
    },
}

_KALEIDO_DISABLED = False


@dataclass
class ChartConfig:
    """Configuration for a single chart in Chart Studio or the PDF Report Queue."""

    chart_id: str
    chart_type: str
    title: str
    x_col: str | None = None
    y_col: str | None = None
    color_col: str | None = None
    x_label: str = ""
    y_label: str = ""
    theme: str = "Publication Light"
    barmode: str = "group"
    show_trendline: bool = False
    nbins: int = 30
    caption: str = ""
    extra: dict[str, Any] = field(default_factory=dict)


def _get_theme(name: str) -> dict[str, Any]:
    """Return theme dictionary, falling back to Publication Light."""
    return THEMES.get(name, THEMES["Publication Light"])


def _validate_columns(df: pd.DataFrame, config: ChartConfig, lang: str = "en") -> None:
    """Validate that required columns exist and match chart requirements."""
    if df.empty:
        raise ValueError(t("plotter.err_empty_df", lang=lang))

    ctype = config.chart_type
    ctype_label = translate_chart_type(ctype, lang=lang)
    if ctype == "Correlation Heatmap":
        num_cols = df.select_dtypes(include="number").columns.tolist()
        if len(num_cols) < 2:
            raise ValueError(t("plotter.err_heatmap_cols", lang=lang))
        return

    if ctype in {"Line Chart", "Scatter Plot"}:
        if not config.x_col or config.x_col not in df.columns:
            raise ValueError(t("plotter.err_need_x", lang=lang, chart_type=ctype_label))
        if not config.y_col or config.y_col not in df.columns:
            raise ValueError(t("plotter.err_need_y", lang=lang, chart_type=ctype_label))
    elif ctype == "Bar Chart":
        if not config.x_col or config.x_col not in df.columns:
            raise ValueError(t("plotter.err_need_x", lang=lang, chart_type=ctype_label))
        if config.y_col:
            if config.y_col not in df.columns:
                raise ValueError(t("plotter.err_invalid_y", lang=lang))
            if not pd.api.types.is_numeric_dtype(df[config.y_col]):
                raise ValueError(t("plotter.err_bar_y_non_numeric", lang=lang, col=config.y_col))
    elif ctype == "Histogram":
        if not config.x_col or config.x_col not in df.columns:
            raise ValueError(t("plotter.err_need_x", lang=lang, chart_type=ctype_label))
    elif ctype == "Box Plot":
        if not config.y_col or config.y_col not in df.columns:
            raise ValueError(t("plotter.err_need_y", lang=lang, chart_type=ctype_label))
        y_num = pd.to_numeric(df[config.y_col], errors="coerce").dropna()
        if y_num.empty:
            raise ValueError(t("plotter.err_box_y_non_numeric", lang=lang, col=config.y_col))
    else:
        raise ValueError(t("plotter.err_unsupported_type", lang=lang, chart_type=ctype))


def _compute_ols_fit(
    x_series: pd.Series,
    y_series: pd.Series,
) -> tuple[np.ndarray, np.ndarray, float] | None:
    """Compute a 1D linear OLS trendline (x_line, y_line, r2) using NumPy."""
    x_num = pd.to_numeric(x_series, errors="coerce")
    y_num = pd.to_numeric(y_series, errors="coerce")
    valid = x_num.notna() & y_num.notna()
    if int(valid.sum()) < 2:
        return None

    xv = x_num[valid].to_numpy(dtype=float)
    yv = y_num[valid].to_numpy(dtype=float)
    if np.allclose(xv, xv[0]):
        return None

    slope, intercept = np.polyfit(xv, yv, 1)
    y_pred = slope * xv + intercept
    ss_res = float(np.sum((yv - y_pred) ** 2))
    ss_tot = float(np.sum((yv - np.mean(yv)) ** 2))
    r2 = 1.0 - (ss_res / ss_tot) if ss_tot > 0 else 1.0

    x_line = np.array([xv.min(), xv.max()], dtype=float)
    y_line = slope * x_line + intercept
    return x_line, y_line, r2


def build_plotly_figure(df: pd.DataFrame, config: ChartConfig, lang: str = "en") -> go.Figure:
    """Build an interactive themed Plotly figure from a ChartConfig."""
    _validate_columns(df, config, lang=lang)
    theme = _get_theme(config.theme)
    palette = theme["palette"]
    color_arg = config.color_col if config.color_col and config.color_col in df.columns else None

    count_label = t("plotter.label_count", lang=lang)
    missing_label = t("plotter.label_missing", lang=lang)
    trendline_label = t("plotter.label_ols_trendline", lang=lang)

    x_title = config.x_label.strip() or (config.x_col or "")
    y_title = config.y_label.strip() or (config.y_col or "")

    if config.chart_type == "Line Chart":
        plot_df = df.sort_values(by=config.x_col).copy()
        fig = px.line(
            plot_df,
            x=config.x_col,
            y=config.y_col,
            color=color_arg,
            title=config.title,
            color_discrete_sequence=palette,
            markers=len(plot_df) <= 60,
        )
    elif config.chart_type == "Bar Chart":
        if config.y_col:
            fig = px.bar(
                df,
                x=config.x_col,
                y=config.y_col,
                color=color_arg,
                barmode=config.barmode,
                title=config.title,
                color_discrete_sequence=palette,
            )
        else:
            counts = df[config.x_col].fillna(missing_label).astype(str).value_counts().reset_index()
            counts.columns = [config.x_col, count_label]
            fig = px.bar(
                counts,
                x=config.x_col,
                y=count_label,
                title=config.title,
                color_discrete_sequence=palette,
            )
            y_title = config.y_label.strip() or count_label
    elif config.chart_type == "Scatter Plot":
        fig = px.scatter(
            df,
            x=config.x_col,
            y=config.y_col,
            color=color_arg,
            title=config.title,
            color_discrete_sequence=palette,
            opacity=0.85,
        )
        if config.show_trendline:
            fit = _compute_ols_fit(df[config.x_col], df[config.y_col])
            if fit is not None:
                x_line, y_line, r2 = fit
                fig.add_trace(
                    go.Scatter(
                        x=x_line,
                        y=y_line,
                        mode="lines",
                        name=f"{trendline_label} (R² = {r2:.3f})",
                        line={"color": theme["trendline_color"], "width": 2.2, "dash": "dash"},
                    )
                )
    elif config.chart_type == "Histogram":
        fig = px.histogram(
            df,
            x=config.x_col,
            color=color_arg,
            nbins=int(config.nbins),
            title=config.title,
            color_discrete_sequence=palette,
            opacity=0.82,
        )
        y_title = config.y_label.strip() or count_label
    elif config.chart_type == "Box Plot":
        fig = px.box(
            df,
            x=config.x_col if config.x_col in df.columns else None,
            y=config.y_col,
            color=color_arg,
            title=config.title,
            color_discrete_sequence=palette,
            points="outliers",
        )
    else:  # Correlation Heatmap
        corr = df.select_dtypes(include="number").corr(numeric_only=True)
        fig = px.imshow(
            corr,
            text_auto=".2f",
            zmin=-1,
            zmax=1,
            aspect="auto",
            color_continuous_scale=theme["heatmap_colorscale"],
            title=config.title,
        )
        x_title = config.x_label.strip()
        y_title = config.y_label.strip()

    fig.update_layout(
        paper_bgcolor=theme["paper_bg"],
        plot_bgcolor=theme["plot_bg"],
        font={"color": theme["font_color"], "family": theme["font_family"], "size": 12},
        title={"text": config.title, "x": 0.02, "xanchor": "left", "font": {"size": 16}},
        margin={"l": 56, "r": 28, "t": 56, "b": 52},
        legend={"orientation": "h", "yanchor": "bottom", "y": 1.02, "xanchor": "right", "x": 1.0},
        xaxis_title=x_title if x_title else None,
        yaxis_title=y_title if y_title else None,
    )
    fig.update_xaxes(
        showgrid=True,
        gridcolor=theme["grid_color"],
        linecolor=theme["axis_color"],
        tickfont={"color": theme["axis_color"]},
    )
    fig.update_yaxes(
        showgrid=True,
        gridcolor=theme["grid_color"],
        linecolor=theme["axis_color"],
        tickfont={"color": theme["axis_color"]},
    )
    return fig


def render_matplotlib_png(
    df: pd.DataFrame,
    config: ChartConfig,
    dpi: int = 200,
    lang: str = "en",
) -> bytes:
    """Render any ChartConfig into a high-resolution PNG using Matplotlib's OO API."""
    _validate_columns(df, config, lang=lang)
    theme = _get_theme(config.theme)
    palette = theme["palette"]

    count_label = t("plotter.label_count", lang=lang)
    missing_label = t("plotter.label_missing", lang=lang)
    trendline_label = t("plotter.label_ols_trendline", lang=lang)

    fig = Figure(figsize=(9.6, 5.2), dpi=dpi, facecolor=theme["paper_bg"])
    canvas = FigureCanvasAgg(fig)
    ax = fig.add_subplot(111, facecolor=theme["plot_bg"])

    x_title = config.x_label.strip() or (config.x_col or "")
    y_title = config.y_label.strip() or (config.y_col or "")
    color_col = config.color_col if config.color_col and config.color_col in df.columns else None

    if config.chart_type == "Line Chart":
        if not pd.api.types.is_numeric_dtype(df[config.y_col]):
            raise ValueError(t("plotter.err_line_y_non_numeric", lang=lang, col=config.y_col))
        plot_df = df.sort_values(by=config.x_col).copy()
        if color_col:
            for idx, (grp_name, grp) in enumerate(plot_df.groupby(color_col, dropna=False)):
                c = palette[idx % len(palette)]
                ax.plot(grp[config.x_col], grp[config.y_col], label=str(grp_name), color=c, linewidth=1.8)
            ax.legend(frameon=False, fontsize=8, labelcolor=theme["font_color"])
        else:
            ax.plot(plot_df[config.x_col], plot_df[config.y_col], color=palette[0], linewidth=1.9)
        if pd.api.types.is_datetime64_any_dtype(plot_df[config.x_col]):
            fig.autofmt_xdate(rotation=25)
            ax.xaxis.set_major_formatter(mdates.AutoDateFormatter(ax.xaxis.get_major_locator()))

    elif config.chart_type == "Bar Chart":
        if config.y_col:
            if color_col:
                pivot = df.pivot_table(
                    index=config.x_col,
                    columns=color_col,
                    values=config.y_col,
                    aggfunc="mean",
                ).fillna(0)
                cats = [str(v) for v in pivot.index]
                x_idx = np.arange(len(cats))
                n_groups = max(1, len(pivot.columns))
                if config.barmode == "stack":
                    bottom = np.zeros(len(cats))
                    for idx, col_name in enumerate(pivot.columns):
                        vals = pivot[col_name].to_numpy(dtype=float)
                        ax.bar(
                            x_idx,
                            vals,
                            bottom=bottom,
                            label=str(col_name),
                            color=palette[idx % len(palette)],
                        )
                        bottom += vals
                else:
                    width = 0.8 / n_groups
                    for idx, col_name in enumerate(pivot.columns):
                        offset = (idx - (n_groups - 1) / 2.0) * width
                        ax.bar(
                            x_idx + offset,
                            pivot[col_name].to_numpy(dtype=float),
                            width=width,
                            label=str(col_name),
                            color=palette[idx % len(palette)],
                        )
                ax.set_xticks(x_idx)
                ax.set_xticklabels(cats, rotation=25 if len(cats) > 6 else 0, ha="right" if len(cats) > 6 else "center")
                ax.legend(frameon=False, fontsize=8, labelcolor=theme["font_color"])
            else:
                agg = df.groupby(config.x_col, dropna=False)[config.y_col].mean()
                cats = [str(v) for v in agg.index]
                ax.bar(np.arange(len(cats)), agg.to_numpy(dtype=float), color=palette[0])
                ax.set_xticks(np.arange(len(cats)))
                ax.set_xticklabels(cats, rotation=25 if len(cats) > 6 else 0, ha="right" if len(cats) > 6 else "center")
        else:
            counts = df[config.x_col].fillna(missing_label).astype(str).value_counts()
            cats = list(counts.index)
            ax.bar(np.arange(len(cats)), counts.to_numpy(dtype=float), color=palette[0])
            ax.set_xticks(np.arange(len(cats)))
            ax.set_xticklabels(cats, rotation=25 if len(cats) > 6 else 0, ha="right" if len(cats) > 6 else "center")
            y_title = config.y_label.strip() or count_label

    elif config.chart_type == "Scatter Plot":
        if color_col:
            for idx, (grp_name, grp) in enumerate(df.groupby(color_col, dropna=False)):
                c = palette[idx % len(palette)]
                ax.scatter(grp[config.x_col], grp[config.y_col], label=str(grp_name), color=c, alpha=0.82, s=36)
        else:
            ax.scatter(df[config.x_col], df[config.y_col], color=palette[0], alpha=0.82, s=36)

        if config.show_trendline:
            fit = _compute_ols_fit(df[config.x_col], df[config.y_col])
            if fit is not None:
                x_line, y_line, r2 = fit
                ax.plot(
                    x_line,
                    y_line,
                    linestyle="--",
                    linewidth=2.0,
                    color=theme["trendline_color"],
                    label=f"{trendline_label} (R² = {r2:.3f})",
                )
        if color_col or config.show_trendline:
            ax.legend(frameon=False, fontsize=8, labelcolor=theme["font_color"])

    elif config.chart_type == "Histogram":
        if pd.api.types.is_numeric_dtype(df[config.x_col]):
            if color_col:
                groups = [grp[config.x_col].dropna().to_numpy() for _, grp in df.groupby(color_col, dropna=False)]
                labels = [str(name) for name, _ in df.groupby(color_col, dropna=False)]
                for idx, (vals, lbl) in enumerate(zip(groups, labels)):
                    if len(vals) > 0:
                        ax.hist(vals, bins=int(config.nbins), alpha=0.6, label=lbl, color=palette[idx % len(palette)])
                ax.legend(frameon=False, fontsize=8, labelcolor=theme["font_color"])
            else:
                vals = df[config.x_col].dropna().to_numpy()
                ax.hist(vals, bins=int(config.nbins), alpha=0.85, color=palette[0], edgecolor=theme["paper_bg"])
        else:
            x_series = df[config.x_col].fillna(missing_label).astype(str)
            if color_col:
                c_series = df[color_col].fillna(missing_label).astype(str)
                ct = pd.crosstab(x_series, c_series)
                if len(ct) > 25:
                    top_idx = x_series.value_counts().head(25).index
                    ct = ct.loc[ct.index.isin(top_idx)]
                cats = [str(v) for v in ct.index]
                x_idx = np.arange(len(cats))
                n_groups = max(1, len(ct.columns))
                width = 0.8 / n_groups
                for idx, col_name in enumerate(ct.columns):
                    offset = (idx - (n_groups - 1) / 2.0) * width
                    ax.bar(
                        x_idx + offset,
                        ct[col_name].to_numpy(dtype=float),
                        width=width,
                        label=str(col_name),
                        color=palette[idx % len(palette)],
                        alpha=0.85,
                    )
                ax.set_xticks(x_idx)
                ax.set_xticklabels(cats, rotation=25 if len(cats) > 6 else 0, ha="right" if len(cats) > 6 else "center")
                ax.legend(frameon=False, fontsize=8, labelcolor=theme["font_color"])
            else:
                counts = x_series.value_counts().head(30)
                cats = list(counts.index)
                ax.bar(np.arange(len(cats)), counts.to_numpy(dtype=float), color=palette[0], alpha=0.85)
                ax.set_xticks(np.arange(len(cats)))
                ax.set_xticklabels(cats, rotation=25 if len(cats) > 6 else 0, ha="right" if len(cats) > 6 else "center")
        y_title = config.y_label.strip() or count_label

    elif config.chart_type == "Box Plot":
        group_col = config.x_col if config.x_col and config.x_col in df.columns else color_col
        if group_col:
            grouped_data: list[np.ndarray] = []
            labels: list[str] = []
            for name, grp in df.groupby(group_col, dropna=False):
                vals = pd.to_numeric(grp[config.y_col], errors="coerce").dropna().to_numpy()
                if len(vals) > 0:
                    grouped_data.append(vals)
                    labels.append(str(name))
            if not grouped_data:
                raise ValueError(t("plotter.err_box_y_non_numeric", lang=lang, col=config.y_col))
            bp = ax.boxplot(grouped_data, tick_labels=labels, patch_artist=True)
            for idx, patch in enumerate(bp["boxes"]):
                patch.set_facecolor(palette[idx % len(palette)])
                patch.set_alpha(0.75)
        else:
            vals = pd.to_numeric(df[config.y_col], errors="coerce").dropna().to_numpy()
            if len(vals) == 0:
                raise ValueError(t("plotter.err_box_y_non_numeric", lang=lang, col=config.y_col))
            bp = ax.boxplot([vals], tick_labels=[config.y_col], patch_artist=True)
            bp["boxes"][0].set_facecolor(palette[0])
            bp["boxes"][0].set_alpha(0.75)

        for element in ("whiskers", "caps", "medians"):
            for item in bp[element]:
                item.set_color(theme["font_color"])

    else:  # Correlation Heatmap
        corr = df.select_dtypes(include="number").corr(numeric_only=True)
        matrix = corr.to_numpy(dtype=float)
        im = ax.imshow(matrix, cmap=theme["mpl_cmap"], vmin=-1.0, vmax=1.0, aspect="auto")
        cols = [str(c) for c in corr.columns]
        ax.set_xticks(np.arange(len(cols)))
        ax.set_yticks(np.arange(len(cols)))
        ax.set_xticklabels(cols, rotation=30, ha="right", fontsize=8)
        ax.set_yticklabels(cols, fontsize=8)
        for i in range(len(cols)):
            for j in range(len(cols)):
                val = matrix[i, j]
                txt_color = "#FFFFFF" if abs(val) > 0.55 and config.theme != "Engineering Mono" else theme["font_color"]
                ax.text(j, i, f"{val:.2f}", ha="center", va="center", color=txt_color, fontsize=8)
        cbar = fig.colorbar(im, ax=ax, fraction=0.046, pad=0.04)
        cbar.ax.tick_params(colors=theme["axis_color"], labelsize=8)
        x_title = config.x_label.strip()
        y_title = config.y_label.strip()

    ax.set_title(config.title, loc="left", fontsize=13, fontweight="bold", color=theme["font_color"], pad=12)
    if x_title:
        ax.set_xlabel(x_title, fontsize=10, color=theme["font_color"], labelpad=8)
    if y_title:
        ax.set_ylabel(y_title, fontsize=10, color=theme["font_color"], labelpad=8)

    if config.chart_type != "Correlation Heatmap":
        ax.grid(True, color=theme["grid_color"], linestyle="-", linewidth=0.7, alpha=0.8)
        ax.set_axisbelow(True)

    ax.tick_params(colors=theme["axis_color"], labelsize=9)
    for spine in ax.spines.values():
        spine.set_color(theme["grid_color"])

    fig.tight_layout()
    buf = io.BytesIO()
    canvas.print_png(buf)
    buf.seek(0)
    return buf.getvalue()


def render_chart_png(
    df: pd.DataFrame,
    config: ChartConfig,
    fig: go.Figure | None = None,
    lang: str = "en",
) -> tuple[bytes, str]:
    """Render a chart to PNG bytes, preferring Kaleido and falling back to Matplotlib."""
    global _KALEIDO_DISABLED  # noqa: PLW0603

    if not _KALEIDO_DISABLED:
        try:
            import kaleido  # noqa: F401

            plotly_fig = fig if fig is not None else build_plotly_figure(df, config, lang=lang)
            png_bytes = plotly_fig.to_image(format="png", width=1100, height=600, scale=2)
            if png_bytes:
                return png_bytes, "kaleido"
        except Exception:
            _KALEIDO_DISABLED = True

    png_bytes = render_matplotlib_png(df, config, lang=lang)
    return png_bytes, "matplotlib"
