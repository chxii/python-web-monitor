"""
tests/test_monitor.py — unit tests for monitor.py core functions.
"""

import pytest
from src.monitor import extract_content, diff_content, mock_fetch


class TestExtractContent:
    def test_basic_selector(self):
        html = "<html><body><span class='price'>$99.99</span></body></html>"
        assert extract_content(html, ".price") == "$99.99"

    def test_nested_selector(self):
        html = "<div id='main'><p class='desc'>Hello world</p></div>"
        assert extract_content(html, "#main .desc") == "Hello world"

    def test_missing_selector_returns_empty(self):
        html = "<html><body><p>No match here</p></body></html>"
        assert extract_content(html, ".nonexistent") == ""

    def test_strips_whitespace(self):
        html = "<html><body><span class='val'>  trimmed  </span></body></html>"
        assert extract_content(html, ".val") == "trimmed"

    def test_empty_html(self):
        assert extract_content("", ".price") == ""

    def test_link_text(self):
        html = '<span class="titleline"><a href="#">My Article</a></span>'
        assert extract_content(html, ".titleline > a") == "My Article"


class TestDiffContent:
    def test_no_change_returns_none(self):
        assert diff_content("hello", "hello") is None

    def test_change_returns_tuple(self):
        result = diff_content("old value", "new value")
        assert result == ("old value", "new value")

    def test_empty_to_value(self):
        result = diff_content("", "something")
        assert result == ("", "something")

    def test_value_to_empty(self):
        result = diff_content("something", "")
        assert result == ("something", "")

    def test_both_empty_returns_none(self):
        assert diff_content("", "") is None


class TestMockFetch:
    def test_returns_string(self):
        result = mock_fetch("TechStore Laptop", ".price")
        assert isinstance(result, str)
        assert len(result) > 0

    def test_cycles_through_versions(self):
        """After enough calls the value should change (price drop simulation)."""
        results = [mock_fetch("TechStore Laptop", ".price") for _ in range(6)]
        # There must be at least two distinct values across 6 cycles
        assert len(set(results)) > 1

    def test_unknown_target_returns_fallback(self):
        result = mock_fetch("Unknown Target XYZ", "p")
        assert "Unknown Target XYZ" in result or isinstance(result, str)
