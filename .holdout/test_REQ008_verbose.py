"""Tests for REQ-008: Verbose flag.

Verifies that --verbose shows all checked URLs with status, and that without
--verbose only broken URLs (and the summary) appear.
"""

from unittest.mock import patch, MagicMock

import pytest


class TestVerboseShowsAll:
    """REQ-008 AC1, AC3: --verbose shows all URLs."""

    def test_verbose_shows_valid_urls(self, invoke_main, md_file):
        """REQ-008 AC1: GIVEN --verbose and a file with two valid URLs
        WHEN the run completes THEN both URLs appear in the output with their status."""
        path = md_file("[a](https://valid1.example.com) [b](https://valid2.example.com)")
        with patch("requests.head") as mock_head:
            mock_head.return_value = MagicMock(status_code=200)
            exit_code, stdout, stderr = invoke_main("--verbose", str(path))
        assert "https://valid1.example.com" in stdout
        assert "https://valid2.example.com" in stdout

    def test_verbose_shows_mixed_valid_and_broken(self, invoke_main, md_file):
        """REQ-008 AC3: GIVEN --verbose and a file with one valid and one broken URL
        WHEN the run completes THEN both URLs appear in the output."""
        path = md_file("[good](https://good.example.com) [bad](https://bad.example.com)")
        with patch("requests.head") as mock_head:
            def side_effect(url, **kwargs):
                resp = MagicMock()
                if "bad" in url:
                    resp.status_code = 404
                else:
                    resp.status_code = 200
                return resp
            mock_head.side_effect = side_effect
            exit_code, stdout, stderr = invoke_main("--verbose", str(path))
        assert "https://good.example.com" in stdout
        assert "https://bad.example.com" in stdout


class TestNonVerboseHidesValid:
    """REQ-008 AC2: Without --verbose, valid URLs are not shown per-file."""

    def test_non_verbose_hides_valid_urls(self, invoke_main, md_file):
        """REQ-008 AC2: GIVEN no --verbose flag and a file with two valid URLs
        WHEN the run completes THEN neither valid URL appears in the per-file output
        (only the summary line)."""
        path = md_file("[a](https://hidden1.example.com) [b](https://hidden2.example.com)")
        with patch("requests.head") as mock_head:
            mock_head.return_value = MagicMock(status_code=200)
            exit_code, stdout, stderr = invoke_main(str(path))
        # Valid URLs should NOT appear in non-verbose output (only summary)
        lines = stdout.strip().split("\n")
        # Filter to non-summary lines
        non_summary_lines = [l for l in lines if not l.startswith("Checked")]
        for line in non_summary_lines:
            assert "https://hidden1.example.com" not in line
            assert "https://hidden2.example.com" not in line

    def test_non_verbose_still_shows_broken(self, invoke_main, md_file):
        """REQ-008 AC2: Without --verbose, broken URLs are still shown."""
        path = md_file("[bad](https://broken-visible.example.com)")
        with patch("requests.head") as mock_head:
            mock_head.return_value = MagicMock(status_code=404)
            exit_code, stdout, stderr = invoke_main(str(path))
        assert "https://broken-visible.example.com" in stdout
