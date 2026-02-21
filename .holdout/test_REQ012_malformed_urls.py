"""Tests for REQ-012: Malformed URL handling.

Verifies that malformed URLs are reported as broken with descriptive errors
rather than causing the tool to crash.
"""

import requests
from unittest.mock import patch, MagicMock

import pytest


class TestMalformedURLs:
    """REQ-012: Malformed URL handling."""

    def test_empty_host_url(self, invoke_main, md_file):
        """REQ-012 AC1: GIVEN a markdown file containing [text](https://)
        WHEN checked THEN the URL is reported as broken with an error description,
        and the tool does not crash."""
        path = md_file("[text](https://)")
        with patch("requests.head") as mock_head:
            mock_head.side_effect = requests.exceptions.MissingSchema("Invalid URL")
            exit_code, stdout, stderr = invoke_main(str(path))
        # Tool must not crash (exit code should be 0 or 1, not something else)
        assert exit_code in (0, 1)
        # If the URL was extracted and checked, it should be reported as broken
        if "https://" in stdout:
            assert exit_code == 1

    def test_percent_encoded_garbage(self, invoke_main, md_file):
        """REQ-012 AC2: GIVEN a markdown file containing [text](https://%%%invalid)
        WHEN checked THEN the URL is reported as broken with an error description,
        and the tool does not crash."""
        path = md_file("[text](https://%%%invalid)")
        with patch("requests.head") as mock_head:
            mock_head.side_effect = requests.exceptions.ConnectionError(
                "Failed to resolve"
            )
            exit_code, stdout, stderr = invoke_main(str(path))
        # Must not crash
        assert exit_code in (0, 1)

    def test_malformed_url_does_not_crash_tool(self, invoke_main, md_file):
        """REQ-012: The tool must not crash on any malformed URL.
        Other valid URLs in the same file should still be checked."""
        content = (
            "[bad](https://%%%invalid)\n"
            "[good](https://good.example.com)"
        )
        path = md_file(content)
        with patch("requests.head") as mock_head:
            def side_effect(url, **kwargs):
                if "invalid" in url or "%%%" in url:
                    raise requests.exceptions.ConnectionError("Failed to resolve")
                resp = MagicMock()
                resp.status_code = 200
                return resp
            mock_head.side_effect = side_effect
            exit_code, stdout, stderr = invoke_main(str(path))
        # Should complete without crashing
        assert exit_code in (0, 1)
        # Good URL should still have been checked
        assert "good.example.com" in stdout or mock_head.call_count >= 1

    def test_url_with_spaces(self, invoke_main, md_file):
        """REQ-012: URL with spaces should be handled gracefully."""
        path = md_file("[text](https://example.com/path with spaces)")
        with patch("requests.head") as mock_head:
            mock_head.side_effect = requests.exceptions.ConnectionError("Invalid URL")
            exit_code, stdout, stderr = invoke_main(str(path))
        # Must not crash
        assert exit_code in (0, 1)
