"""Tests for REQ-011: Summary line.

Verifies the summary line format: 'Checked N URLs in M files: X broken'
"""

from unittest.mock import patch, MagicMock

import pytest


class TestSummaryLine:
    """REQ-011: Summary line format and content."""

    def test_summary_format_with_broken(self, invoke_main, md_files):
        """REQ-011 AC1: GIVEN 3 unique URLs across 2 files with 1 broken
        WHEN the run completes THEN the last line of stdout is
        'Checked 3 URLs in 2 files: 1 broken'."""
        paths = md_files({
            "file1.md": "[a](https://url-one.example.com) [b](https://url-two.example.com)",
            "file2.md": "[c](https://url-three.example.com)",
        })
        with patch("requests.head") as mock_head:
            def side_effect(url, **kwargs):
                resp = MagicMock()
                if "url-two" in url:
                    resp.status_code = 404
                else:
                    resp.status_code = 200
                return resp
            mock_head.side_effect = side_effect
            exit_code, stdout, stderr = invoke_main(
                str(paths["file1.md"]), str(paths["file2.md"])
            )
        last_line = stdout.strip().split("\n")[-1]
        assert last_line == "Checked 3 URLs in 2 files: 1 broken"

    def test_summary_zero_urls(self, invoke_main, md_file):
        """REQ-011 AC2: GIVEN 0 URLs in 1 file WHEN the run completes
        THEN the last line of stdout is 'Checked 0 URLs in 1 files: 0 broken'."""
        path = md_file("No links here at all.")
        exit_code, stdout, stderr = invoke_main(str(path))
        last_line = stdout.strip().split("\n")[-1]
        assert last_line == "Checked 0 URLs in 1 files: 0 broken"

    def test_summary_all_valid(self, invoke_main, md_file):
        """REQ-011: Summary with all valid URLs."""
        path = md_file("[a](https://s1.example.com) [b](https://s2.example.com)")
        with patch("requests.head") as mock_head:
            mock_head.return_value = MagicMock(status_code=200)
            exit_code, stdout, stderr = invoke_main(str(path))
        last_line = stdout.strip().split("\n")[-1]
        assert last_line == "Checked 2 URLs in 1 files: 0 broken"

    def test_summary_all_broken(self, invoke_main, md_files):
        """REQ-011: Summary with all broken URLs."""
        paths = md_files({
            "bad1.md": "[a](https://bad-a.example.com)",
            "bad2.md": "[b](https://bad-b.example.com)",
        })
        with patch("requests.head") as mock_head:
            mock_head.return_value = MagicMock(status_code=500)
            exit_code, stdout, stderr = invoke_main(
                str(paths["bad1.md"]), str(paths["bad2.md"])
            )
        last_line = stdout.strip().split("\n")[-1]
        assert last_line == "Checked 2 URLs in 2 files: 2 broken"

    def test_summary_is_last_line(self, invoke_main, md_file):
        """REQ-011: Summary must be the last line of stdout."""
        path = md_file("[link](https://lastline.example.com)")
        with patch("requests.head") as mock_head:
            mock_head.return_value = MagicMock(status_code=404)
            exit_code, stdout, stderr = invoke_main(str(path))
        last_line = stdout.strip().split("\n")[-1]
        assert last_line.startswith("Checked ")
        assert "broken" in last_line

    def test_summary_single_file_single_url(self, invoke_main, md_file):
        """REQ-011: Simplest case, 1 URL in 1 file."""
        path = md_file("[link](https://single.example.com)")
        with patch("requests.head") as mock_head:
            mock_head.return_value = MagicMock(status_code=200)
            exit_code, stdout, stderr = invoke_main(str(path))
        last_line = stdout.strip().split("\n")[-1]
        assert last_line == "Checked 1 URLs in 1 files: 0 broken"
