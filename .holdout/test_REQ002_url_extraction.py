"""Tests for REQ-002: URL extraction from markdown.

Verifies that linkcheck correctly extracts HTTP/HTTPS URLs from both markdown
inline link syntax and raw URLs, while ignoring non-HTTP schemes.
"""

from unittest.mock import patch, MagicMock

import pytest


class TestInlineLinkExtraction:
    """REQ-002 AC1: Markdown inline link syntax."""

    def test_extracts_url_from_inline_link(self, invoke_main, md_file):
        """REQ-002 AC1: GIVEN a markdown file containing [example](https://example.com)
        WHEN scanned THEN the URL https://example.com is extracted."""
        path = md_file("[example](https://example.com)")
        with patch("requests.head") as mock_head:
            mock_head.return_value = MagicMock(status_code=200)
            exit_code, stdout, stderr = invoke_main("--verbose", str(path))
        assert "https://example.com" in stdout

    def test_extracts_http_url_from_inline_link(self, invoke_main, md_file):
        """REQ-002 AC1: Also works for http:// (not just https://)."""
        path = md_file("[example](http://example.com)")
        with patch("requests.head") as mock_head:
            mock_head.return_value = MagicMock(status_code=200)
            exit_code, stdout, stderr = invoke_main("--verbose", str(path))
        assert "http://example.com" in stdout


class TestRawURLExtraction:
    """REQ-002 AC2: Raw URLs in text."""

    def test_extracts_raw_url(self, invoke_main, md_file):
        """REQ-002 AC2: GIVEN a markdown file containing a raw URL not inside link syntax
        WHEN scanned THEN the URL is extracted."""
        path = md_file("Visit https://example.com for more info.")
        with patch("requests.head") as mock_head:
            mock_head.return_value = MagicMock(status_code=200)
            exit_code, stdout, stderr = invoke_main("--verbose", str(path))
        assert "https://example.com" in stdout

    def test_extracts_raw_http_url(self, invoke_main, md_file):
        """REQ-002 AC2: Raw http:// URL (not https://)."""
        path = md_file("See http://rawurl.example.org/page for details.")
        with patch("requests.head") as mock_head:
            mock_head.return_value = MagicMock(status_code=200)
            exit_code, stdout, stderr = invoke_main("--verbose", str(path))
        assert "http://rawurl.example.org/page" in stdout


class TestNonHTTPSchemes:
    """REQ-002 AC3: Non-HTTP schemes are ignored."""

    def test_ftp_url_not_extracted(self, invoke_main, md_file):
        """REQ-002 AC3: GIVEN a markdown file containing [text](ftp://example.com)
        WHEN scanned THEN the URL is not extracted (only http/https)."""
        path = md_file("[text](ftp://example.com)")
        exit_code, stdout, stderr = invoke_main("--verbose", str(path))
        assert "ftp://example.com" not in stdout
        assert "0 URLs" in stdout or "Checked 0" in stdout

    def test_mailto_url_not_extracted(self, invoke_main, md_file):
        """REQ-002 AC3: mailto: links should not be extracted."""
        path = md_file("[email](mailto:user@example.com)")
        exit_code, stdout, stderr = invoke_main("--verbose", str(path))
        assert "mailto:" not in stdout
        assert "0 URLs" in stdout or "Checked 0" in stdout


class TestComplexURLs:
    """REQ-002 AC4: URLs with query strings, fragments, etc."""

    def test_url_with_query_and_fragment(self, invoke_main, md_file):
        """REQ-002 AC4: GIVEN a URL with query and fragment WHEN scanned
        THEN the full URL including query and fragment is extracted."""
        url = "https://example.com/path?q=1&r=2#frag"
        path = md_file(f"[text]({url})")
        with patch("requests.head") as mock_head:
            mock_head.return_value = MagicMock(status_code=200)
            exit_code, stdout, stderr = invoke_main("--verbose", str(path))
        assert url in stdout

    def test_url_with_path_components(self, invoke_main, md_file):
        """REQ-002 AC4: URL with multiple path components."""
        url = "https://example.com/a/b/c/page.html"
        path = md_file(f"[text]({url})")
        with patch("requests.head") as mock_head:
            mock_head.return_value = MagicMock(status_code=200)
            exit_code, stdout, stderr = invoke_main("--verbose", str(path))
        assert url in stdout


class TestEmptyAndNoURLFiles:
    """REQ-002 AC5, AC6: Empty files and files with no URLs."""

    def test_empty_file_no_error(self, invoke_main, md_file):
        """REQ-002 AC5: GIVEN an empty markdown file WHEN scanned
        THEN zero URLs are extracted and no error occurs."""
        path = md_file("")
        exit_code, stdout, stderr = invoke_main(str(path))
        assert exit_code == 0
        assert "0 URLs" in stdout or "Checked 0" in stdout

    def test_file_with_no_urls(self, invoke_main, md_file):
        """REQ-002 AC6: GIVEN a markdown file with no URLs WHEN scanned
        THEN zero URLs are extracted and no error occurs."""
        path = md_file("# Just a heading\n\nSome text without any links.\n\n- bullet 1\n- bullet 2")
        exit_code, stdout, stderr = invoke_main(str(path))
        assert exit_code == 0
        assert "0 URLs" in stdout or "Checked 0" in stdout


class TestMultipleURLsInFile:
    """Additional coverage: multiple URLs in a single file."""

    def test_multiple_inline_links_extracted(self, invoke_main, md_file):
        """REQ-002: Multiple inline links in one file are all extracted."""
        content = (
            "Check [first](https://first.example.com) and "
            "[second](https://second.example.com) and "
            "[third](https://third.example.com)"
        )
        path = md_file(content)
        with patch("requests.head") as mock_head:
            mock_head.return_value = MagicMock(status_code=200)
            exit_code, stdout, stderr = invoke_main("--verbose", str(path))
        assert "https://first.example.com" in stdout
        assert "https://second.example.com" in stdout
        assert "https://third.example.com" in stdout

    def test_mixed_inline_and_raw_urls(self, invoke_main, md_file):
        """REQ-002: Mix of inline links and raw URLs."""
        content = (
            "[inline](https://inline.example.com)\n\n"
            "Also see https://raw.example.com for details."
        )
        path = md_file(content)
        with patch("requests.head") as mock_head:
            mock_head.return_value = MagicMock(status_code=200)
            exit_code, stdout, stderr = invoke_main("--verbose", str(path))
        assert "https://inline.example.com" in stdout
        assert "https://raw.example.com" in stdout
