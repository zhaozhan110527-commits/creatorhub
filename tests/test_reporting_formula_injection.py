"""Spreadsheet formula injection through scraped titles in exports.

The trend CSV and the Excel reports already prefix a leading ``=``/``+``/
``-``/``@`` with a quote, but a title that starts with whitespace or a tab
before the formula character slipped through: spreadsheet apps trim that
leading whitespace when importing CSV and evaluate the cell. The CSV export
also wrote the work id and capture source without any sanitising at all.
"""
import importlib.util
from pathlib import Path

_spec = importlib.util.spec_from_file_location(
    "reporting",
    Path(__file__).resolve().parents[1] / "app" / "reporting.py",
)
reporting = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(reporting)


def test_leading_formula_characters_are_quoted():
    for value in ("=2+5", "+2+5", "-2+5", "@SUM(A1:A9)"):
        assert reporting._text(value) == "'" + value


def test_whitespace_before_formula_character_is_quoted():
    for value in (" =2+5", "\t=2+5", "  @SUM(A1:A9)", "\t+cmd|' /C calc'!A0"):
        result = reporting._text(value)
        assert result.startswith("'"), (value, result)
        assert result[1:] == value


def test_ordinary_titles_are_unchanged():
    for value in ("hello = world", "  spaced title", "-50% off sale today", ""):
        # A leading '-' is quoted by design (it can start a formula); the
        # others must pass through untouched.
        expected = "'" + value if value.startswith("-") else value
        assert reporting._text(value) == expected
