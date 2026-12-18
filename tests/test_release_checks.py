"""Release, packaging, and documentation verification tests."""

from __future__ import annotations

import importlib
import py_compile
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def test_license_mit_and_author():
    license_path = ROOT / "LICENSE"
    assert license_path.is_file()
    content = license_path.read_text(encoding="utf-8")
    assert "MIT" in content
    assert "f0rlinux-git" in content


def test_pyproject_toml_valid_and_entrypoint():
    pyproject_path = ROOT / "pyproject.toml"
    assert pyproject_path.is_file()
    data = tomllib.loads(pyproject_path.read_text(encoding="utf-8"))

    project = data["project"]
    assert project["name"].lower() == "sheetplotter"

    authors_text = str(project.get("authors", ""))
    assert "f0rlinux-git" in authors_text

    scripts = project.get("scripts", {})
    assert scripts.get("sheetplotter") == "core.cli:main"


def test_run_sh_exists_with_strict_lf():
    run_sh = ROOT / "scripts" / "run.sh"
    assert run_sh.is_file()
    raw = run_sh.read_bytes()
    assert b"\r\n" not in raw, "scripts/run.sh must use strict LF line endings"
    assert b"\n" in raw


def test_readmes_exist_and_cross_link():
    readme_en = ROOT / "README.md"
    readme_tr = ROOT / "README.tr.md"
    assert readme_en.is_file()
    assert readme_tr.is_file()

    en_text = readme_en.read_text(encoding="utf-8")
    tr_text = readme_tr.read_text(encoding="utf-8")
    assert "README.tr.md" in en_text
    assert "README.md" in tr_text


def test_font_assets_exist():
    css = ROOT / "assets" / "fonts" / "figtree.css"
    ofl = ROOT / "assets" / "fonts" / "OFL.txt"
    assert css.is_file()
    assert ofl.is_file()


def test_core_cli_imports_cleanly():
    cli = importlib.import_module("core.cli")
    assert callable(getattr(cli, "main", None))


def test_app_py_compiles_cleanly():
    app_path = ROOT / "app.py"
    assert app_path.is_file()
    py_compile.compile(str(app_path), doraise=True)
