"""Streamlit AppTest integration tests for EN/TR UI, demo loading, cleaning, charts, and PDF."""

from __future__ import annotations

from pathlib import Path

from streamlit.testing.v1 import AppTest

from core.i18n import t

APP_PATH = str(Path(__file__).resolve().parent.parent / "app.py")


def test_app_empty_state_and_language_switch():
    at = AppTest.from_file(APP_PATH, default_timeout=30)
    at.run()
    assert not at.exception
    assert any(b.label == t("empty.load_structural", "en") for b in at.button)

    # Switch to Turkish via sidebar language radio
    at.radio(key="lang_selector").set_value("tr").run()
    assert not at.exception
    assert any(b.label == t("empty.load_structural", "tr") for b in at.button)

    # Switch back to English
    at.radio(key="lang_selector").set_value("en").run()
    assert not at.exception
    assert any(b.label == t("empty.load_structural", "en") for b in at.button)


def test_app_demo_clean_charts_and_pdf_flow():
    at = AppTest.from_file(APP_PATH, default_timeout=30)
    at.run()
    assert not at.exception

    # Load first demo dataset from empty state
    load_btn = [b for b in at.button if b.label == t("empty.load_structural", "en")][0]
    load_btn.click().run()
    assert not at.exception

    # Should now have 4 tabs
    assert len(at.tabs) == 4

    # Trigger cleaning apply button
    apply_btn = [b for b in at.button if b.label == t("clean.apply_btn", "en")][0]
    apply_btn.click().run()
    assert not at.exception

    # Add chart to PDF queue
    add_label = t("charts.add_to_report_btn", "en", count=0, max_count=5)
    add_btn = [b for b in at.button if b.label == add_label][0]
    add_btn.click().run()
    assert not at.exception

    # Queue count should now be 1/5
    updated_add_label = t("charts.add_to_report_btn", "en", count=1, max_count=5)
    assert any(b.label == updated_add_label for b in at.button)

    # Generate A4 PDF
    gen_btn = [b for b in at.button if b.label == t("export.generate_pdf_btn", "en")][0]
    gen_btn.click().run()
    assert not at.exception

    # Switch to Turkish with loaded workspace and verify no exceptions
    at.radio(key="lang_selector").set_value("tr").run()
    assert not at.exception
    assert any(b.label == t("export.generate_pdf_btn", "tr") for b in at.button)


def test_app_theme_switch_clear_cache_and_author_footer():
    at = AppTest.from_file(APP_PATH, default_timeout=30)
    at.run()
    assert not at.exception

    # Confirm author footer appears in sidebar markdown
    sidebar_md = "\n".join(m.value for m in at.sidebar.markdown)
    assert "f0rlinux-git" in sidebar_md
    assert "https://github.com/f0rlinux-git" in sidebar_md

    # Switch theme light -> dark -> light in EN
    at.radio(key="theme_selector").set_value("dark").run()
    assert not at.exception
    assert at.session_state["ui_theme"] == "dark"
    at.radio(key="theme_selector").set_value("light").run()
    assert not at.exception
    assert at.session_state["ui_theme"] == "light"

    # Click clear_cache_btn in EN
    at.button(key="clear_cache_btn").click().run()
    assert not at.exception

    # Switch to TR and test theme switch + clear_cache_btn
    at.radio(key="lang_selector").set_value("tr").run()
    assert not at.exception
    at.radio(key="theme_selector").set_value("dark").run()
    assert not at.exception
    assert at.session_state["ui_theme"] == "dark"
    at.radio(key="theme_selector").set_value("light").run()
    assert not at.exception
    assert at.session_state["ui_theme"] == "light"

    at.button(key="clear_cache_btn").click().run()
    assert not at.exception
