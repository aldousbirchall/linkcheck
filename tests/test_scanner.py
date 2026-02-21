"""Tests for URL extraction from markdown files."""
from __future__ import annotations

import pytest

from linkcheck.scanner import extract_urls


class TestExtractUrls:
    """Tests for extract_urls function."""

    def test_inline_link(self, md_file):
        """Extracts URL from markdown inline link."""
        path = md_file("[Example](https://example.com)")
        result = extract_urls(path)
        assert len(result) == 1
        assert result[0].url == "https://example.com"
        assert result[0].file_path == path
        assert result[0].line_number == 1

    def test_raw_url(self, md_file):
        """Extracts raw URL from text."""
        path = md_file("Visit https://example.com for more info.")
        result = extract_urls(path)
        assert len(result) == 1
        assert result[0].url == "https://example.com"

    def test_http_url(self, md_file):
        """Extracts http:// URLs (not just https://)."""
        path = md_file("See http://example.com")
        result = extract_urls(path)
        assert len(result) == 1
        assert result[0].url == "http://example.com"

    def test_no_double_count_inline_link(self, md_file):
        """URL in inline link is not also extracted as raw URL."""
        path = md_file("[Example](https://example.com)")
        result = extract_urls(path)
        assert len(result) == 1

    def test_non_http_url_ignored(self, md_file):
        """Non-HTTP URLs (ftp, mailto, etc.) are not extracted."""
        path = md_file("ftp://files.example.com\nmailto:user@example.com")
        result = extract_urls(path)
        assert len(result) == 0

    def test_preserves_query_string(self, md_file):
        """Query strings are preserved in extracted URLs."""
        path = md_file("https://example.com/search?q=test&page=1")
        result = extract_urls(path)
        assert result[0].url == "https://example.com/search?q=test&page=1"

    def test_preserves_fragment(self, md_file):
        """Fragment identifiers are preserved in extracted URLs."""
        path = md_file("https://example.com/page#section")
        result = extract_urls(path)
        assert result[0].url == "https://example.com/page#section"

    def test_preserves_path(self, md_file):
        """Path components are preserved."""
        path = md_file("https://example.com/a/b/c")
        result = extract_urls(path)
        assert result[0].url == "https://example.com/a/b/c"

    def test_empty_file(self, md_file):
        """Empty file returns empty list."""
        path = md_file("")
        result = extract_urls(path)
        assert result == []

    def test_no_urls(self, md_file):
        """File with no URLs returns empty list."""
        path = md_file("# Just a heading\n\nSome text with no links.")
        result = extract_urls(path)
        assert result == []

    def test_line_numbers_1_indexed(self, md_file):
        """Line numbers are 1-indexed."""
        path = md_file("no url\nhttps://example.com\nno url")
        result = extract_urls(path)
        assert result[0].line_number == 2

    def test_multiple_urls_per_line(self, md_file):
        """Multiple URLs on one line are all extracted."""
        path = md_file("See https://a.com and https://b.com")
        result = extract_urls(path)
        assert len(result) == 2
        urls = {r.url for r in result}
        assert urls == {"https://a.com", "https://b.com"}

    def test_multiple_lines(self, md_file):
        """URLs across multiple lines are extracted with correct line numbers."""
        content = "https://first.com\n\nhttps://second.com\n"
        path = md_file(content)
        result = extract_urls(path)
        assert len(result) == 2
        assert result[0].line_number == 1
        assert result[1].line_number == 3

    def test_mixed_inline_and_raw(self, md_file):
        """Both inline links and raw URLs are extracted."""
        content = "[Link](https://inline.com) and https://raw.com"
        path = md_file(content)
        result = extract_urls(path)
        assert len(result) == 2
        urls = [r.url for r in result]
        assert "https://inline.com" in urls
        assert "https://raw.com" in urls

    def test_file_not_found(self):
        """FileNotFoundError raised for nonexistent path."""
        with pytest.raises(FileNotFoundError):
            extract_urls("/nonexistent/path.md")

    def test_url_with_trailing_punctuation(self, md_file):
        """URLs followed by common punctuation are handled."""
        # The raw URL regex stops at whitespace, ), ], >
        path = md_file("Check https://example.com/path.")
        result = extract_urls(path)
        # The period may or may not be included depending on regex
        # The important thing is a URL is extracted
        assert len(result) == 1
        assert result[0].url.startswith("https://example.com/path")

    def test_url_in_angle_brackets(self, md_file):
        """URL in angle brackets does not include the closing bracket."""
        path = md_file("See <https://example.com> for details")
        result = extract_urls(path)
        assert len(result) == 1
        assert result[0].url == "https://example.com"
