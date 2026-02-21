"""Tests for REQ-004: GET fallback on 405.

Verifies that when a HEAD request returns 405, the system retries with GET.
"""

from unittest.mock import patch, MagicMock

import pytest


class TestGetFallbackOn405:
    """REQ-004: GET fallback when HEAD returns 405."""

    def test_head_405_get_200_reports_valid(self, invoke_main, md_file):
        """REQ-004 AC1: GIVEN a URL that returns 405 for HEAD but 200 for GET
        WHEN checked THEN the URL is reported as valid."""
        path = md_file("[link](https://head405get200.example.com)")
        with patch("requests.head") as mock_head, \
             patch("requests.get") as mock_get:
            mock_head.return_value = MagicMock(status_code=405)
            mock_get.return_value = MagicMock(status_code=200)
            exit_code, stdout, stderr = invoke_main(str(path))
        assert exit_code == 0
        mock_get.assert_called()

    def test_head_405_get_404_reports_broken(self, invoke_main, md_file):
        """REQ-004 AC2: GIVEN a URL that returns 405 for HEAD and 404 for GET
        WHEN checked THEN the URL is reported as broken with status 404."""
        path = md_file("[link](https://head405get404.example.com)")
        with patch("requests.head") as mock_head, \
             patch("requests.get") as mock_get:
            mock_head.return_value = MagicMock(status_code=405)
            mock_get.return_value = MagicMock(status_code=404)
            exit_code, stdout, stderr = invoke_main(str(path))
        assert exit_code == 1
        assert "404" in stdout

    def test_head_405_triggers_get_call(self, invoke_main, md_file):
        """REQ-004 AC1: Verify that GET is actually called after HEAD 405."""
        url = "https://fallback-check.example.com"
        path = md_file(f"[link]({url})")
        with patch("requests.head") as mock_head, \
             patch("requests.get") as mock_get:
            mock_head.return_value = MagicMock(status_code=405)
            mock_get.return_value = MagicMock(status_code=200)
            exit_code, stdout, stderr = invoke_main(str(path))
        mock_get.assert_called()

    def test_head_200_does_not_trigger_get(self, invoke_main, md_file):
        """REQ-004: When HEAD returns 200, GET should not be called."""
        path = md_file("[link](https://no-fallback.example.com)")
        with patch("requests.head") as mock_head, \
             patch("requests.get") as mock_get:
            mock_head.return_value = MagicMock(status_code=200)
            exit_code, stdout, stderr = invoke_main(str(path))
        mock_get.assert_not_called()

    def test_head_404_does_not_trigger_get_fallback(self, invoke_main, md_file):
        """REQ-004: GET fallback is only for 405, not other 4xx codes."""
        path = md_file("[link](https://head404.example.com)")
        with patch("requests.head") as mock_head, \
             patch("requests.get") as mock_get:
            mock_head.return_value = MagicMock(status_code=404)
            exit_code, stdout, stderr = invoke_main(str(path))
        mock_get.assert_not_called()
        assert exit_code == 1
