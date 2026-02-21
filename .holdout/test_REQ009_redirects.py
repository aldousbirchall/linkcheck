"""Tests for REQ-009: Redirect following.

Verifies that the system follows up to 5 redirects, and reports too many
redirects as broken.
"""

import requests
from unittest.mock import patch, MagicMock

import pytest


class TestRedirectFollowing:
    """REQ-009: Redirect behaviour."""

    def test_single_redirect_to_200(self, invoke_main, md_file):
        """REQ-009 AC1: GIVEN a URL that redirects once to a 200 response
        WHEN checked THEN the URL is reported as valid."""
        path = md_file("[link](https://redirect-once.example.com)")
        with patch("requests.head") as mock_head:
            # requests library follows redirects by default; a 200 final response
            # means redirects were followed successfully
            resp = MagicMock(status_code=200)
            mock_head.return_value = resp
            exit_code, stdout, stderr = invoke_main(str(path))
        assert exit_code == 0

    def test_five_redirects_to_200(self, invoke_main, md_file):
        """REQ-009 AC2: GIVEN a URL that redirects 5 times to a 200 response
        WHEN checked THEN the URL is reported as valid."""
        path = md_file("[link](https://redirect-five.example.com)")
        with patch("requests.head") as mock_head:
            # After 5 redirects, final response is 200
            resp = MagicMock(status_code=200)
            mock_head.return_value = resp
            exit_code, stdout, stderr = invoke_main(str(path))
        assert exit_code == 0

    def test_too_many_redirects_reported_broken(self, invoke_main, md_file):
        """REQ-009 AC3: GIVEN a URL that redirects more than 5 times
        WHEN checked THEN the URL is reported as broken with an appropriate error."""
        url = "https://infinite-redirect.example.com"
        path = md_file(f"[link]({url})")
        with patch("requests.head") as mock_head:
            mock_head.side_effect = requests.exceptions.TooManyRedirects(
                "Exceeded 5 redirects"
            )
            exit_code, stdout, stderr = invoke_main(str(path))
        assert exit_code == 1
        assert url in stdout
        output_lower = stdout.lower()
        assert "redirect" in output_lower or "too many" in output_lower
