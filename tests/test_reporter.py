"""Tests for output formatting."""
from __future__ import annotations

from linkcheck import CheckResult, ExtractedURL
from linkcheck.reporter import format_results, format_summary


class TestFormatResults:
    """Tests for format_results function."""

    def test_broken_link_shown(self):
        """Broken link appears in non-verbose output."""
        extracted = [ExtractedURL("https://bad.com", "f.md", 1)]
        results = {
            "https://bad.com": CheckResult("https://bad.com", True, 404, "404"),
        }
        lines = format_results(["f.md"], extracted, results)
        assert "f.md:" in lines
        assert "  [BROKEN] https://bad.com (404)" in lines

    def test_valid_link_hidden_non_verbose(self):
        """Valid links are hidden in non-verbose mode."""
        extracted = [ExtractedURL("https://ok.com", "f.md", 1)]
        results = {
            "https://ok.com": CheckResult("https://ok.com", False, 200, None),
        }
        lines = format_results(["f.md"], extracted, results)
        assert lines == []

    def test_valid_link_shown_verbose(self):
        """Valid links appear in verbose mode."""
        extracted = [ExtractedURL("https://ok.com", "f.md", 1)]
        results = {
            "https://ok.com": CheckResult("https://ok.com", False, 200, None),
        }
        lines = format_results(["f.md"], extracted, results, verbose=True)
        assert "f.md:" in lines
        assert "  [  OK  ] https://ok.com (200)" in lines

    def test_mixed_broken_and_valid_verbose(self):
        """Both broken and valid shown in verbose mode."""
        extracted = [
            ExtractedURL("https://ok.com", "f.md", 1),
            ExtractedURL("https://bad.com", "f.md", 2),
        ]
        results = {
            "https://ok.com": CheckResult("https://ok.com", False, 200, None),
            "https://bad.com": CheckResult("https://bad.com", True, 404, "404"),
        }
        lines = format_results(["f.md"], extracted, results, verbose=True)
        assert "  [  OK  ] https://ok.com (200)" in lines
        assert "  [BROKEN] https://bad.com (404)" in lines

    def test_connection_error_display(self):
        """Connection error shows error text, not status code."""
        extracted = [ExtractedURL("https://bad.com", "f.md", 1)]
        results = {
            "https://bad.com": CheckResult(
                "https://bad.com", True, None, "Connection Error"
            ),
        }
        lines = format_results(["f.md"], extracted, results)
        assert "  [BROKEN] https://bad.com (Connection Error)" in lines

    def test_file_header_format(self):
        """File header is file_path followed by colon."""
        extracted = [ExtractedURL("https://bad.com", "docs/guide.md", 1)]
        results = {
            "https://bad.com": CheckResult("https://bad.com", True, 404, "404"),
        }
        lines = format_results(["docs/guide.md"], extracted, results)
        assert lines[0] == "docs/guide.md:"

    def test_multiple_files(self):
        """Multiple files each get their own header."""
        extracted = [
            ExtractedURL("https://bad1.com", "a.md", 1),
            ExtractedURL("https://bad2.com", "b.md", 1),
        ]
        results = {
            "https://bad1.com": CheckResult("https://bad1.com", True, 404, "404"),
            "https://bad2.com": CheckResult("https://bad2.com", True, 500, "500"),
        }
        lines = format_results(["a.md", "b.md"], extracted, results)
        assert "a.md:" in lines
        assert "b.md:" in lines

    def test_file_with_no_broken_skipped_non_verbose(self):
        """File with only valid URLs produces no output in non-verbose mode."""
        extracted = [
            ExtractedURL("https://ok.com", "good.md", 1),
            ExtractedURL("https://bad.com", "bad.md", 1),
        ]
        results = {
            "https://ok.com": CheckResult("https://ok.com", False, 200, None),
            "https://bad.com": CheckResult("https://bad.com", True, 404, "404"),
        }
        lines = format_results(["good.md", "bad.md"], extracted, results)
        assert "good.md:" not in lines
        assert "bad.md:" in lines

    def test_same_url_multiple_files(self):
        """Same URL in multiple files is reported under each file."""
        extracted = [
            ExtractedURL("https://bad.com", "a.md", 1),
            ExtractedURL("https://bad.com", "b.md", 3),
        ]
        results = {
            "https://bad.com": CheckResult("https://bad.com", True, 404, "404"),
        }
        lines = format_results(["a.md", "b.md"], extracted, results)
        assert "a.md:" in lines
        assert "b.md:" in lines
        broken_lines = [line for line in lines if "[BROKEN]" in line]
        assert len(broken_lines) == 2

    def test_file_with_zero_urls_no_output(self):
        """File with zero URLs produces no per-file output."""
        lines = format_results(["empty.md"], [], {})
        assert lines == []

    def test_duplicate_url_same_file_listed_once(self):
        """Same URL appearing multiple times in one file is listed once."""
        extracted = [
            ExtractedURL("https://bad.com", "f.md", 1),
            ExtractedURL("https://bad.com", "f.md", 5),
        ]
        results = {
            "https://bad.com": CheckResult("https://bad.com", True, 404, "404"),
        }
        lines = format_results(["f.md"], extracted, results)
        broken_lines = [line for line in lines if "[BROKEN]" in line]
        assert len(broken_lines) == 1


class TestFormatSummary:
    """Tests for format_summary function."""

    def test_basic_format(self):
        """Summary has exact format."""
        result = format_summary(5, 2, 1)
        assert result == "Checked 5 URLs in 2 files: 1 broken"

    def test_zero_broken(self):
        """Zero broken links."""
        result = format_summary(3, 1, 0)
        assert result == "Checked 3 URLs in 1 files: 0 broken"

    def test_zero_urls(self):
        """Zero URLs."""
        result = format_summary(0, 1, 0)
        assert result == "Checked 0 URLs in 1 files: 0 broken"

    def test_many_files(self):
        """Multiple files and URLs."""
        result = format_summary(100, 20, 5)
        assert result == "Checked 100 URLs in 20 files: 5 broken"
