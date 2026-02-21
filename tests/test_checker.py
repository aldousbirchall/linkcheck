"""Tests for HTTP URL validation (all HTTP requests mocked)."""
from __future__ import annotations

from unittest.mock import MagicMock, patch

import requests

from linkcheck import CheckResult, ExtractedURL
from linkcheck.checker import check_url, check_urls


def _mock_response(status_code: int = 200):
    """Create a mock response object."""
    resp = MagicMock()
    resp.status_code = status_code
    return resp


class TestCheckUrl:
    """Tests for check_url function."""

    @patch("linkcheck.checker.requests.head")
    def test_valid_url(self, mock_head):
        """200 response returns is_broken=False."""
        mock_head.return_value = _mock_response(200)
        result = check_url("https://example.com")
        assert result.is_broken is False
        assert result.status_code == 200
        assert result.error is None
        assert result.url == "https://example.com"

    @patch("linkcheck.checker.requests.head")
    def test_404_is_broken(self, mock_head):
        """404 response returns is_broken=True."""
        mock_head.return_value = _mock_response(404)
        result = check_url("https://example.com/missing")
        assert result.is_broken is True
        assert result.status_code == 404
        assert result.error is not None

    @patch("linkcheck.checker.requests.head")
    def test_500_is_broken(self, mock_head):
        """500 response returns is_broken=True."""
        mock_head.return_value = _mock_response(500)
        result = check_url("https://example.com/error")
        assert result.is_broken is True
        assert result.status_code == 500

    @patch("linkcheck.checker.requests.get")
    @patch("linkcheck.checker.requests.head")
    def test_405_falls_back_to_get(self, mock_head, mock_get):
        """405 from HEAD triggers GET fallback."""
        mock_head.return_value = _mock_response(405)
        mock_get.return_value = _mock_response(200)
        result = check_url("https://example.com")
        assert result.is_broken is False
        assert result.status_code == 200
        mock_get.assert_called_once()

    @patch("linkcheck.checker.requests.get")
    @patch("linkcheck.checker.requests.head")
    def test_405_get_also_broken(self, mock_head, mock_get):
        """405 from HEAD and broken GET is still broken."""
        mock_head.return_value = _mock_response(405)
        mock_get.return_value = _mock_response(503)
        result = check_url("https://example.com")
        assert result.is_broken is True
        assert result.status_code == 503

    @patch("linkcheck.checker.requests.head")
    def test_301_redirect_ok(self, mock_head):
        """Redirect that lands on 200 is not broken."""
        mock_head.return_value = _mock_response(200)
        result = check_url("https://example.com/old")
        assert result.is_broken is False

    @patch("linkcheck.checker.requests.head")
    def test_timeout_error(self, mock_head):
        """Timeout returns is_broken=True with error message."""
        mock_head.side_effect = requests.Timeout("timed out")
        result = check_url("https://example.com", timeout=1)
        assert result.is_broken is True
        assert result.status_code is None
        assert result.error == "Timeout"

    @patch("linkcheck.checker.requests.head")
    def test_connection_error(self, mock_head):
        """Connection error returns is_broken=True."""
        mock_head.side_effect = requests.ConnectionError("DNS failure")
        result = check_url("https://unreachable.invalid")
        assert result.is_broken is True
        assert result.status_code is None
        assert result.error == "Connection Error"

    @patch("linkcheck.checker.requests.head")
    def test_ssl_error(self, mock_head):
        """SSL error returns is_broken=True."""
        mock_head.side_effect = requests.exceptions.SSLError("cert error")
        result = check_url("https://bad-cert.example.com")
        assert result.is_broken is True
        assert result.error == "SSL Error"

    @patch("linkcheck.checker.requests.head")
    def test_too_many_redirects(self, mock_head):
        """Too many redirects returns is_broken=True."""
        mock_head.side_effect = requests.TooManyRedirects("too many")
        result = check_url("https://loop.example.com")
        assert result.is_broken is True
        assert result.error == "Too Many Redirects"

    @patch("linkcheck.checker.requests.head")
    def test_user_agent_header(self, mock_head):
        """User-Agent header is set."""
        mock_head.return_value = _mock_response(200)
        check_url("https://example.com")
        call_kwargs = mock_head.call_args[1]
        assert call_kwargs["headers"]["User-Agent"] == "linkcheck/1.0"

    @patch("linkcheck.checker.requests.head")
    def test_timeout_passed(self, mock_head):
        """Configured timeout is passed to requests."""
        mock_head.return_value = _mock_response(200)
        check_url("https://example.com", timeout=30)
        call_kwargs = mock_head.call_args[1]
        assert call_kwargs["timeout"] == 30

    @patch("linkcheck.checker.requests.head")
    def test_redirects_enabled(self, mock_head):
        """allow_redirects is True."""
        mock_head.return_value = _mock_response(200)
        check_url("https://example.com")
        call_kwargs = mock_head.call_args[1]
        assert call_kwargs["allow_redirects"] is True

    @patch("linkcheck.checker.requests.head")
    def test_invalid_url(self, mock_head):
        """Invalid URL returns is_broken=True."""
        mock_head.side_effect = requests.exceptions.MissingSchema("no schema")
        result = check_url("not-a-url")
        assert result.is_broken is True
        assert result.error == "Invalid URL"


class TestCheckUrls:
    """Tests for check_urls deduplication."""

    @patch("linkcheck.checker.check_url")
    def test_deduplicates(self, mock_check):
        """Same URL checked only once."""
        mock_check.return_value = CheckResult(
            url="https://example.com",
            is_broken=False,
            status_code=200,
            error=None,
        )
        urls = [
            ExtractedURL("https://example.com", "a.md", 1),
            ExtractedURL("https://example.com", "b.md", 5),
        ]
        results = check_urls(urls)
        assert mock_check.call_count == 1
        assert "https://example.com" in results

    @patch("linkcheck.checker.check_url")
    def test_multiple_unique_urls(self, mock_check):
        """Different URLs are each checked once."""
        mock_check.side_effect = lambda url, **kw: CheckResult(
            url=url, is_broken=False, status_code=200, error=None
        )
        urls = [
            ExtractedURL("https://a.com", "f.md", 1),
            ExtractedURL("https://b.com", "f.md", 2),
            ExtractedURL("https://c.com", "f.md", 3),
        ]
        results = check_urls(urls)
        assert mock_check.call_count == 3
        assert len(results) == 3

    @patch("linkcheck.checker.check_url")
    def test_timeout_passed_through(self, mock_check):
        """Timeout parameter is forwarded."""
        mock_check.return_value = CheckResult(
            url="https://example.com",
            is_broken=False,
            status_code=200,
            error=None,
        )
        urls = [ExtractedURL("https://example.com", "f.md", 1)]
        check_urls(urls, timeout=30)
        mock_check.assert_called_once_with("https://example.com", timeout=30)

    @patch("linkcheck.checker.check_url")
    def test_empty_list(self, mock_check):
        """Empty URL list returns empty dict."""
        results = check_urls([])
        assert results == {}
        mock_check.assert_not_called()
