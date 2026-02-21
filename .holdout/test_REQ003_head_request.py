"""Tests for REQ-003: HTTP HEAD request checking.

Verifies that linkcheck uses HEAD requests to check URLs and that a 200
response is reported as valid.
"""

from unittest.mock import patch, MagicMock, call

import pytest


class TestHeadRequestUsed:
    """REQ-003 AC1, AC2: HEAD request is used and 200 means valid."""

    def test_valid_url_head_200(self, invoke_main, md_file, mock_http):
        """REQ-003 AC1: GIVEN a URL that responds to HEAD with status 200
        WHEN checked THEN the URL is reported as valid."""
        path = md_file("[link](https://valid.example.com)")
        mock_http.head.return_value = MagicMock(status_code=200)
        exit_code, stdout, stderr = invoke_main(str(path))
        assert exit_code == 0

    def test_only_head_request_sent(self, invoke_main, md_file, mock_http):
        """REQ-003 AC2: GIVEN a URL that responds to HEAD with status 200
        WHEN checked THEN only a HEAD request was sent (not GET)."""
        path = md_file("[link](https://headonly.example.com)")
        mock_http.head.return_value = MagicMock(status_code=200)
        exit_code, stdout, stderr = invoke_main(str(path))
        mock_http.head.assert_called()
        mock_http.get.assert_not_called()

    def test_head_request_called_with_url(self, invoke_main, md_file, mock_http):
        """REQ-003 AC2: The HEAD request is made to the correct URL."""
        url = "https://specific-url-for-head.example.com/page"
        path = md_file(f"[link]({url})")
        mock_http.head.return_value = MagicMock(status_code=200)
        exit_code, stdout, stderr = invoke_main(str(path))
        # Verify the URL was passed to session.head
        called_urls = [c.args[0] if c.args else c.kwargs.get("url", "") for c in mock_http.head.call_args_list]
        assert url in called_urls or any(url in str(c) for c in mock_http.head.call_args_list)
