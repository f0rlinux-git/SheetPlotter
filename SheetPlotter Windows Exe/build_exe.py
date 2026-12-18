"""Build standalone SheetPlotter.exe into 'SheetPlotter Windows Exe/' via PyInstaller."""

from __future__ import annotations

import importlib.metadata
import subprocess
import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
EXE_DIR = Path(__file__).resolve().parent
LAUNCHER_PATH = EXE_DIR / "launcher.py"
ICON_PATH = ROOT_DIR / "assets" / "logo.ico"
WORK_DIR = ROOT_DIR / "build" / "pyinstaller"

METADATA_CANDIDATES = (
    "streamlit",
    "plotly",
    "pandas",
    "numpy",
    "fpdf2",
    "openpyxl",
    "xlrd",
    "matplotlib",
    "altair",
    "pyarrow",
)

COLLECT_DATA_PACKAGES = (
    "streamlit",
    "plotly",
    "matplotlib",
    "fpdf",
)

HIDDEN_IMPORTS = (
    "openpyxl",
    "xlrd",
    "fpdf",
    "core.cleaner",
    "core.demo_data",
    "core.exporter",
    "core.i18n",
    "core.loader",
    "core.plotter",
    "streamlit.runtime.scriptrunner.magic_funcs",
)

EXCLUDE_MODULES = (
    "pytest",
    "tkinter",
    "IPython",
    "jupyter",
    "notebook",
)


def _installed_metadata_flags() -> list[str]:
    """Return --copy-metadata flags only for packages actually installed in this environment."""
    flags: list[str] = []
    for pkg in METADATA_CANDIDATES:
        try:
            importlib.metadata.distribution(pkg)
        except importlib.metadata.PackageNotFoundError:
            continue
        flags.extend(["--copy-metadata", pkg])
    return flags


def main() -> int:
    """Invoke PyInstaller to produce SheetPlotter.exe."""
    WORK_DIR.mkdir(parents=True, exist_ok=True)

    cmd = [
        sys.executable,
        "-m",
        "PyInstaller",
        "--onefile",
        "--console",
        "--clean",
        "--noconfirm",
        "--name",
        "SheetPlotter",
        "--distpath",
        str(EXE_DIR),
        "--workpath",
        str(WORK_DIR),
        "--specpath",
        str(EXE_DIR),
        "--add-data",
        f"{ROOT_DIR / 'app.py'};.",
        "--add-data",
        f"{ROOT_DIR / 'core'};core",
        "--add-data",
        f"{ROOT_DIR / 'assets'};assets",
        "--add-data",
        f"{ROOT_DIR / '.streamlit'};.streamlit",
        "--collect-submodules",
        "streamlit",
    ]

    cmd.extend(_installed_metadata_flags())

    for pkg in COLLECT_DATA_PACKAGES:
        cmd.extend(["--collect-data", pkg])

    for mod in HIDDEN_IMPORTS:
        cmd.extend(["--hidden-import", mod])

    for mod in EXCLUDE_MODULES:
        cmd.extend(["--exclude-module", mod])

    if ICON_PATH.is_file():
        cmd.extend(["--icon", str(ICON_PATH)])

    cmd.append(str(LAUNCHER_PATH))

    print("Running PyInstaller build...")
    result = subprocess.run(cmd, cwd=ROOT_DIR, check=False)
    if result.returncode != 0:
        return int(result.returncode)

    exe_path = EXE_DIR / "SheetPlotter.exe"
    if exe_path.exists():
        size_mb = exe_path.stat().st_size / (1024 * 1024)
        print(f"Built {exe_path} ({size_mb:.1f} MB)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
