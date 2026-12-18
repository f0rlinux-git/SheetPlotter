English | [Türkçe](README.tr.md)

[![CI](https://github.com/f0rlinux-git/SheetPlotter/actions/workflows/ci.yml/badge.svg)](https://github.com/f0rlinux-git/SheetPlotter/actions/workflows/ci.yml)
[![Release](https://img.shields.io/github/v/release/f0rlinux-git/SheetPlotter)](https://github.com/f0rlinux-git/SheetPlotter/releases/latest)

# <img src="assets/logo.svg" alt="SheetPlotter" width="36" height="36" align="absmiddle" /> SheetPlotter

SheetPlotter is a local-first tool for inspecting, cleaning, charting, and turning messy CSV and Excel spreadsheets into A4 PDF reports. Built with Python, Streamlit, Pandas, Plotly, Matplotlib, and `fpdf2`, everything runs on your own machine with zero cloud uploads.

## Why I Built It

Most of the spreadsheets I deal with are not clean database exports. They come with Windows-1254 or Latin-1 encoding, semicolon delimiters, European comma decimals (`12,5`), trailing spaces in headers, duplicate rows, and Excel `=HYPERLINK(...)` formulas that show up as empty cells when read with `data_only=True`.

I did not want to upload internal budgets, sensor logs, or client price lists to random web converters just to clean a few columns and export a readable PDF. I built SheetPlotter so I could drop a file in locally, see what is wrong with it, clean it with an audit trail, plot a few charts, and export an A4 PDF in under a minute.

## Features

- **CSV Encoding and Delimiter Detection**
  - Supports `.csv`, `.xlsx`, and `.xls` files.
  - Automatically probes common encodings (`utf-8-sig`, `utf-8`, `cp1254`, `latin-1`) and delimiters (`,`, `;`, `\t`) instead of failing on Turkish or European CSV exports.
- **Multi-Sheet Excel and Hyperlink Handling**
  - Lets you pick any worksheet from multi-sheet `.xlsx` / `.xls` workbooks.
  - When `openpyxl` reads `.xlsx` files with `data_only=True` and hits a `=HYPERLINK("url", "label")` formula cell whose cached value is `None`, SheetPlotter extracts the display label instead of leaving `NaN`.
- **One-Click Cleaning and Audit Log**
  - Shows a dataset health summary upfront (rows, columns, missing cells, duplicates, memory usage, inferred types, and column-level stats).
  - Applies header/cell whitespace trimming, exact duplicate removal, numeric-string and European comma-decimal parsing, mixed date parsing, and configurable missing-value strategies.
  - Displays live Before/After deltas alongside a step-by-step Cleaning Audit Log, plus a one-click reset back to raw data.
- **6 Chart Types and 3 Themes**
  - **Charts:** Line Chart, Bar Chart, Scatter Plot (with OLS trendline and R²), Histogram, Box Plot, and Correlation Heatmap.
  - **Themes:** Publication Light, Engineering Mono, and Modern Dark.
  - Download any chart directly as a PNG or queue up to 5 charts for the PDF report.
- **Bilingual EN / TR Interface**
  - Switch between English and Turkish at any time from the sidebar. The UI, cleaning audit log, chart labels, and generated PDF report all follow the selected language.
- **Light & Dark Mode**
  - Switch between low-glare **Light** and **Dark** appearance modes directly from the sidebar; the UI and default chart theme adapt together.
- **Unicode A4 PDF Export with Matplotlib Fallback**
  - Generates multi-page A4 PDFs with `fpdf2` containing a cover banner, summary metrics, cleaning audit log, and queued charts.
  - Registers Matplotlib's bundled `DejaVuSans` TrueType fonts so Turkish characters (`ğ`, `ş`, `ı`, `İ`, `ö`, `ü`, `ç`), `€`, and `R²` render properly across Linux, macOS, and Windows.
  - Uses Kaleido for static chart rendering when installed, and falls back to pure-Python Matplotlib rendering automatically so you do not need headless Chrome.

## Screenshots

| Overview (English) | Clean & Audit Log (Turkish) |
|---|---|
| ![Overview](docs/screenshots/overview-en.png) | ![Clean](docs/screenshots/clean-tr.png) |

| Chart Studio (Turkish) |
|---|
| ![Charts](docs/screenshots/charts-tr.png) |

## Installation and Running

Requires Python 3.10 or newer.

### Linux

**Option A — Launcher script (recommended)**

```bash
git clone https://github.com/f0rlinux-git/SheetPlotter.git
cd SheetPlotter
chmod +x scripts/run.sh
./scripts/run.sh
```

`scripts/run.sh` creates `.venv` if missing, installs `requirements.txt` if `streamlit` is not yet installed, and starts the app.

**Option B — Editable install and CLI**

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -e .
sheetplotter
```

### macOS

**Option A — Launcher script (recommended)**

```bash
git clone https://github.com/f0rlinux-git/SheetPlotter.git
cd SheetPlotter
chmod +x scripts/run.sh
./scripts/run.sh
```

**Option B — Editable install and CLI**

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -e .
sheetplotter
```

### Windows

**Option A — Standalone `.exe` (No Python required)**

Download `SheetPlotter.exe` or `SheetPlotter-Windows-v1.1.0.zip` from the [latest GitHub Release](https://github.com/f0rlinux-git/SheetPlotter/releases/latest) and double-click `SheetPlotter.exe`. It starts a local server on `http://127.0.0.1:8501` and opens your browser automatically.

> [!NOTE]
> **Windows Defender / SmartScreen Warning (Not a Virus)**
>
> `SheetPlotter.exe` is 100% open-source and is **NOT** a virus or malware. Because it is packaged as a single-file PyInstaller executable without a paid EV Code Signing Certificate, Windows Defender / SmartScreen may display a *"Windows protected your PC"* warning from an *"Unknown publisher"*.
>
> - **How to run it:** Click **More info** -> **Run anyway**.
> - **Independent verification:** Verify the file hash against `SHA256SUMS.txt` attached to every GitHub Release using `Get-FileHash SheetPlotter.exe -Algorithm SHA256`, inspect the build pipeline in [`.github/workflows/release-windows-exe.yml`](.github/workflows/release-windows-exe.yml), or run/build directly from source.

To rebuild `SheetPlotter.exe` locally into `SheetPlotter Windows Exe/`:

```powershell
.\.venv\Scripts\pip.exe install pyinstaller
.\.venv\Scripts\python.exe "SheetPlotter Windows Exe\build_exe.py"
```

**Option B — Launcher script (PowerShell)**

```powershell
git clone https://github.com/f0rlinux-git/SheetPlotter.git
cd SheetPlotter
.\scripts\run.ps1
```

**Option C — Editable install and CLI**

```powershell
.\.venv\Scripts\Activate.ps1
pip install -e .
sheetplotter
```

## Testing

Install the dev dependencies and run `pytest`:

```bash
pip install -e ".[dev]"
pytest
```

On Windows PowerShell without activating the environment:

```powershell
.\.venv\Scripts\python.exe -m pytest
```

## Project Structure

```text
SheetPlotter/
├── .streamlit/
│   └── config.toml         # Streamlit theme and server config
├── assets/
│   ├── fonts/              # Figtree font CSS and OFL license
│   ├── logo.ico            # Multi-resolution Windows app icon
│   ├── logo.png            # 512x512 app icon and favicon
│   └── logo.svg            # Vector brand logo
├── core/
│   ├── __init__.py
│   ├── cleaner.py          # Dataset profiler, cleaner, and audit log
│   ├── cli.py              # `sheetplotter` CLI entry point
│   ├── demo_data.py        # Built-in flawed sample datasets
│   ├── exporter.py         # CSV, XLSX, and Unicode A4 PDF generator
│   ├── i18n.py             # English and Turkish translations
│   ├── loader.py           # CSV/Excel ingestion and hyperlink extraction
│   └── plotter.py          # Plotly figures and Matplotlib PNG fallback
├── docs/
│   └── screenshots/        # UI screenshots
├── scripts/
│   ├── generate_logo.py    # Pillow brand asset generator
│   ├── run.ps1             # Windows PowerShell launcher
│   └── run.sh              # Linux / macOS launcher
├── SheetPlotter Windows Exe/
│   ├── build_exe.py        # PyInstaller standalone .exe builder
│   ├── launcher.py         # Frozen Streamlit launcher
│   ├── README.md           # Standalone .exe guide
│   └── SheetPlotter.spec   # PyInstaller spec file
├── tests/                  # Pytest suite and fixtures
├── app.py                  # 4-tab Streamlit application
├── LICENSE                 # MIT License
├── pyproject.toml          # PEP 621 package metadata
├── README.md               # English documentation
├── README.tr.md            # Turkish documentation
└── requirements.txt        # Runtime dependencies
```

## Tech Stack

- **UI:** Streamlit
- **Data Processing:** Pandas, NumPy, OpenPyXL, xlrd
- **Visualization:** Plotly, Matplotlib (static PNG fallback)
- **PDF Generation:** `fpdf2` (with DejaVuSans Unicode TTF fonts)
- **Testing:** `pytest`

## Changelog

### v1.1.0
- **Custom Branding & Windows Icon:** Added geometric SheetPlotter logo (`assets/logo.svg`, `assets/logo.png`, multi-resolution `assets/logo.ico`) applied to `SheetPlotter.exe`, the browser favicon, sidebar header, and READMEs.
- **Eye-Comfort Dark Mode:** Added a Light / Dark appearance switcher in the sidebar with a low-glare slate-ink palette, dark-themed widgets and tables, and automatic Chart Studio theme pairing (`Modern Dark` / `Publication Light`).
- **CMD Startup Attribution & ANSI Fix:** Updated `SheetPlotter.exe` and CLI startup banners with creator attribution (`f0rlinux-git`) and GitHub links, Windows console title, and VT100 ANSI processing to eliminate garbled terminal escape codes.
- **Minimal Toolbar & UI Localization:** Hid Streamlit's untranslated top-right `Deploy` button and English developer menu (`toolbarMode = "minimal"`), added a localized `Clear Cache` utility, and added a clickable `f0rlinux-git` GitHub footer link.
- **Windows Defender / SmartScreen Docs & SHA-256 Checksums:** Added EN/TR reassurance guides explaining why unsigned PyInstaller binaries trigger SmartScreen, plus automated `SHA256SUMS.txt` release checksums.

### v1.0.0
- Initial release: local-first CSV/Excel ingestion, one-click cleaning & audit log, 6 Plotly chart types with Matplotlib PNG fallback, Unicode A4 PDF export, EN/TR UI, and standalone Windows `.exe`.

## License

MIT License — Copyright (c) 2026 [f0rlinux-git](LICENSE).
