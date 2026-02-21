"""Tests for REQ-005: Broken link reporting.

Verifies that broken links are reported with file path, URL, and status code
or error description.
"""

import requests
from unittest.mock import patch, MagicMock

import pytest


class TestHTTPErrorReporting:
    """REQ-005 AC1: HTTP error status codes."""

    def test_404_reports_file_url_status(self, invoke_main, md_file):
        """REQ-005 AC1: GIVEN a URL returning HTTP 404 WHEN checked THEN the output
        includes the file path, the URL, and the status code 404."""
        url = "https://broken-404.example.com/missing"
        path = md_file(f"[link]({url})")
        with patch("requests.head") as mock_head:
            mock_head.return_value = MagicMock(status_code=404)
            exit_code, stdout, stderr = invoke_main(str(path))
        assert str(path) in stdout or path.name in stdout
        assert url in stdout
        assert "404" in stdout

    def test_500_reports_as_broken(self, invoke_main, md_file):
        """REQ-005 AC1: Server error 500 is also reported as broken."""
        url = "https://servererror.example.com"
        path = md_file(f"[link]({url})")
        with patch("requests.head") as mock_head:
            mock_head.return_value = MagicMock(status_code=500)
            exit_code, stdout, stderr = invoke_main(str(path))
        assert exit_code == 1
        assert url in stdout
        assert "500" in stdout

    def test_403_reports_as_broken(self, invoke_main, md_file):
        """REQ-005 AC1: 403 Forbidden is also reported as broken."""
        url = "https://forbidden.example.com"
        path = md_file(f"[link]({url})")
        with patch("requests.head") as mock_head:
            mock_head.return_value = MagicMock(status_code=403)
            exit_code, stdout, stderr = invoke_main(str(path))
        assert exit_code == 1
        assert "403" in stdout


class TestConnectionErrorReporting:
    """REQ-005 AC2-4: Connection errors (timeout, DNS, SSL)."""

    def test_timeout_reports_error_description(self, invoke_main, md_file):
        """REQ-005 AC2: GIVEN a URL that causes a connection timeout WHEN checked
        THEN the output includes the file path, the URL, and a description of the error."""
        url = "https://timeout.example.com"
        path = md_file(f"[link]({url})")
        with patch("requests.head") as mock_head:
            mock_head.side_effect = requests.exceptions.Timeout("Connection timed out")
            exit_code, stdout, stderr = invoke_main(str(path))
        assert exit_code == 1
        assert url in stdout
        output_lower = stdout.lower()
        assert "timeout" in output_lower or "timed out" in output_lower

    def test_dns_failure_reports_error_description(self, invoke_main, md_file):
        """REQ-005 AC3: GIVEN a URL that causes a DNS resolution failure WHEN checked
        THEN the output includes the file path, the URL, and a description of the error."""
        url = "https://dns-fail.example.com"
        path = md_file(f"[link]({url})")
        with patch("requests.head") as mock_head:
            mock_head.side_effect = requests.exceptions.ConnectionError(
                "Failed to resolve 'dns-fail.example.com'"
            )
            exit_code, stdout, stderr = invoke_main(str(path))
        assert exit_code == 1
        assert url in stdout
        output_lower = stdout.lower()
        assert "connection" in output_lower or "error" in output_lower or "dns" in output_lower

    def test_ssl_error_reports_error_description(self, invoke_main, md_file):
        """REQ-005 AC4: GIVEN a URL that causes an SSL error WHEN checked
        THEN the output includes the file path, the URL, and a description of the error."""
        url = "https://ssl-fail.example.com"
        path = md_file(f"[link]({url})")
        with patch("requests.head") as mock_head:
            mock_head.side_effect = requests.exceptions.SSLError("SSL certificate verify failed")
            exit_code, stdout, stderr = invoke_main(str(path))
        assert exit_code == 1
        assert url in stdout
        output_lower = stdout.lower()
        assert "ssl" in output_lower or "certificate" in output_lower or "error" in output_lower

    def test_connection_refused_reports_error(self, invoke_main, md_file):
        """REQ-005 AC2: Connection refused is reported as a broken link."""
        url = "https://refused.example.com"
        path = md_file(f"[link]({url})")
        with patch("requests.head") as mock_head:
            mock_head.side_effect = requests.exceptions.ConnectionError("Connection refused")
            exit_code, stdout, stderr = invoke_main(str(path))
        assert exit_code == 1
        assert url in stdout
