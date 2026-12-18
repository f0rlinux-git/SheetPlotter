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


def test_gitattributes_sh_lf():
    gitattr = ROOT / ".gitattributes"
    assert gitattr.is_file()
    content = gitattr.read_text(encoding="utf-8")
    assert "*.sh text eol=lf" in content


def test_pyproject_urls_point_to_f0rlinux_git():
    data = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))
    urls = data["project"].get("urls", {})
    assert urls, "pyproject.toml must define [project.urls]"
    for key in ("Homepage", "Repository", "Issues", "Releases"):
        assert key in urls, f"Missing [project.urls].{key}"
        assert "github.com/f0rlinux-git/SheetPlotter" in urls[key]


def test_github_workflows_exist_and_valid():
    ci_path = ROOT / ".github" / "workflows" / "ci.yml"
    rel_path = ROOT / ".github" / "workflows" / "release-windows-exe.yml"
    assert ci_path.is_file()
    assert rel_path.is_file()

    ci_text = ci_path.read_text(encoding="utf-8")
    assert "on:" in ci_text
    assert "jobs:" in ci_text
    assert "ubuntu-latest" in ci_text
    assert "macos-latest" in ci_text
    assert "windows-latest" in ci_text
    assert "pytest" in ci_text

    rel_text = rel_path.read_text(encoding="utf-8")
    assert "on:" in rel_text
    assert "jobs:" in rel_text
    assert "windows-latest" in rel_text
    assert "SheetPlotter.exe" in rel_text
    assert "SheetPlotter-Windows-" in rel_text
    assert "gh release" in rel_text

    try:
        import yaml  # type: ignore

        ci_data = yaml.safe_load(ci_text)
        rel_data = yaml.safe_load(rel_text)
        assert isinstance(ci_data, dict) and "jobs" in ci_data
        assert isinstance(rel_data, dict) and "jobs" in rel_data
    except ImportError:
        pass


def test_no_stale_github_f0rlinux_links_in_readmes():
    for rel in ("README.md", "README.tr.md", "SheetPlotter Windows Exe/README.md"):
        p = ROOT / rel
        assert p.is_file(), f"Missing {rel}"
        text = p.read_text(encoding="utf-8")
        assert "github.com/f0rlinux/" not in text, f"Stale github.com/f0rlinux/ URL in {rel}"


def test_brand_logo_assets_exist_and_ico_multiresolution():
    from PIL import Image

    svg = ROOT / "assets" / "logo.svg"
    png = ROOT / "assets" / "logo.png"
    ico = ROOT / "assets" / "logo.ico"
    assert svg.is_file()
    assert png.is_file()
    assert ico.is_file()

    with Image.open(ico) as img:
        sizes = img.info.get("sizes", set())
        assert len(sizes) > 1, f"Expected multi-resolution ICO, got sizes={sizes}"
        assert (256, 256) in sizes, f"Expected 256x256 frame in logo.ico, got sizes={sizes}"


def test_windows_launcher_branding_and_minimal_toolbar():
    launcher = ROOT / "SheetPlotter Windows Exe" / "launcher.py"
    assert launcher.is_file()
    text = launcher.read_text(encoding="utf-8")
    assert "f0rlinux-git" in text
    assert "https://github.com/f0rlinux-git" in text
    assert "--client.toolbarMode=minimal" in text


def test_build_exe_passes_logo_icon():
    build_exe = ROOT / "SheetPlotter Windows Exe" / "build_exe.py"
    assert build_exe.is_file()
    text = build_exe.read_text(encoding="utf-8")
    assert "--icon" in text
    assert "logo.ico" in text


def test_streamlit_config_minimal_toolbar():
    config_path = ROOT / ".streamlit" / "config.toml"
    assert config_path.is_file()
    data = tomllib.loads(config_path.read_text(encoding="utf-8"))
    assert data.get("client", {}).get("toolbarMode") == "minimal"


def test_smartscreen_reassurance_and_sha256sums_documented():
    for rel in (
        "README.md",
        "README.tr.md",
        "SheetPlotter Windows Exe/README.md",
        ".github/workflows/release-windows-exe.yml",
    ):
        text = (ROOT / rel).read_text(encoding="utf-8")
        assert "Windows Defender" in text or "SmartScreen" in text, f"Missing Defender/SmartScreen notice in {rel}"

    workflow_text = (ROOT / ".github/workflows/release-windows-exe.yml").read_text(encoding="utf-8")
    assert "SHA256SUMS.txt" in workflow_text

