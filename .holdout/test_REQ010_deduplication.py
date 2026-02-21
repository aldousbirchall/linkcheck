"""Tests for REQ-010: Duplicate URL deduplication.

Verifies that duplicate URLs across files are checked only once but reported
against all files where they appear.
"""

from unittest.mock import patch, MagicMock

import pytest


class TestDeduplication:
    """REQ-010: Duplicate URL handling."""

    def test_same_url_checked_once(self, invoke_main, md_files):
        """REQ-010 AC1: GIVEN two files both containing https://example.com
        WHEN checked THEN exactly one HTTP request is made for that URL."""
        url = "https://dedup-single-check.example.com"
        paths = md_files({
            "file1.md": f"[link]({url})",
            "file2.md": f"[link]({url})",
        })
        with patch("requests.head") as mock_head:
            mock_head.return_value = MagicMock(status_code=200)
            exit_code, stdout, stderr = invoke_main(
                str(paths["file1.md"]), str(paths["file2.md"])
            )
        # The URL should be checked exactly once
        call_urls = [c.args[0] if c.args else c.kwargs.get("url", "") for c in mock_head.call_args_list]
        url_call_count = sum(1 for u in call_urls if url in str(u))
        assert url_call_count == 1, f"Expected 1 call for {url}, got {url_call_count}"

    def test_broken_url_reported_in_both_files(self, invoke_main, md_files):
        """REQ-010 AC2: GIVEN two files both containing a broken URL
        WHEN checked THEN the broken URL is reported against both files."""
        url = "https://dedup-broken.example.com"
        paths = md_files({
            "alpha.md": f"[link]({url})",
            "beta.md": f"[link]({url})",
        })
        with patch("requests.head") as mock_head:
            mock_head.return_value = MagicMock(status_code=404)
            exit_code, stdout, stderr = invoke_main(
                str(paths["alpha.md"]), str(paths["beta.md"])
            )
        assert exit_code == 1
        # Both filenames should appear in the output
        assert "alpha.md" in stdout
        assert "beta.md" in stdout

    def test_dedup_with_valid_url_across_files(self, invoke_main, md_files):
        """REQ-010 AC1: Valid URL in multiple files is still checked only once."""
        url = "https://dedup-valid.example.com"
        paths = md_files({
            "x.md": f"See {url} for details.",
            "y.md": f"Also at {url} here.",
            "z.md": f"[link]({url})",
        })
        with patch("requests.head") as mock_head:
            mock_head.return_value = MagicMock(status_code=200)
            exit_code, stdout, stderr = invoke_main(
                str(paths["x.md"]), str(paths["y.md"]), str(paths["z.md"])
            )
        call_urls = [str(c) for c in mock_head.call_args_list]
        url_call_count = sum(1 for u in call_urls if url in u)
        assert url_call_count == 1

    def test_different_urls_checked_separately(self, invoke_main, md_files):
        """REQ-010: Different URLs should each be checked."""
        paths = md_files({
            "a.md": "[link](https://unique-a.example.com)",
            "b.md": "[link](https://unique-b.example.com)",
        })
        with patch("requests.head") as mock_head:
            mock_head.return_value = MagicMock(status_code=200)
            exit_code, stdout, stderr = invoke_main(
                str(paths["a.md"]), str(paths["b.md"])
            )
        assert mock_head.call_count == 2

    def test_summary_counts_unique_urls(self, invoke_main, md_files):
        """REQ-010/REQ-011: Summary line should count unique URLs, not total occurrences."""
        url = "https://counted-once.example.com"
        paths = md_files({
            "one.md": f"[link]({url})",
            "two.md": f"[link]({url})",
        })
        with patch("requests.head") as mock_head:
            mock_head.return_value = MagicMock(status_code=200)
            exit_code, stdout, stderr = invoke_main(
                str(paths["one.md"]), str(paths["two.md"])
            )
        # Should be "Checked 1 URLs in 2 files" because 1 unique URL
        assert "1 URLs" in stdout or "Checked 1 URL" in stdout
        assert "2 files" in stdout
