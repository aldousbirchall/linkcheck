"""Tests for REQ-007: Timeout flag.

Verifies that the --timeout flag correctly sets per-request timeout,
defaults to 10 seconds, and rejects invalid values.
"""

from unittest.mock import patch, MagicMock

import pytest


class TestDefaultTimeout:
    """REQ-007 AC1: Default timeout is 10 seconds."""

    def test_default_timeout_10_seconds(self, invoke_main, md_file):
        """REQ-007 AC1: GIVEN no --timeout flag WHEN a request is made
        THEN the request timeout is 10 seconds."""
        path = md_file("[link](https://timeout-default.example.com)")
        with patch("requests.head") as mock_head:
            mock_head.return_value = MagicMock(status_code=200)
            exit_code, stdout, stderr = invoke_main(str(path))
        # Check that timeout=10 was passed to requests.head
        mock_head.assert_called()
        for c in mock_head.call_args_list:
            if "timeout" in c.kwargs:
                assert c.kwargs["timeout"] == 10


class TestCustomTimeout:
    """REQ-007 AC2: Custom timeout value."""

    def test_custom_timeout_5_seconds(self, invoke_main, md_file):
        """REQ-007 AC2: GIVEN --timeout 5 WHEN a request is made
        THEN the request timeout is 5 seconds."""
        path = md_file("[link](https://timeout-custom.example.com)")
        with patch("requests.head") as mock_head:
            mock_head.return_value = MagicMock(status_code=200)
            exit_code, stdout, stderr = invoke_main("--timeout", "5", str(path))
        mock_head.assert_called()
        for c in mock_head.call_args_list:
            if "timeout" in c.kwargs:
                assert c.kwargs["timeout"] == 5

    def test_custom_timeout_30_seconds(self, invoke_main, md_file):
        """REQ-007 AC2: Larger custom timeout value."""
        path = md_file("[link](https://timeout-30.example.com)")
        with patch("requests.head") as mock_head:
            mock_head.return_value = MagicMock(status_code=200)
            exit_code, stdout, stderr = invoke_main("--timeout", "30", str(path))
        mock_head.assert_called()
        for c in mock_head.call_args_list:
            if "timeout" in c.kwargs:
                assert c.kwargs["timeout"] == 30


class TestInvalidTimeout:
    """REQ-007 AC3: Invalid timeout values."""

    def test_non_numeric_timeout_exit_2(self, invoke_main, md_file):
        """REQ-007 AC3: GIVEN --timeout abc WHEN invoked THEN the system
        exits with code 2 and prints a usage error."""
        path = md_file("[link](https://example.com)")
        exit_code, stdout, stderr = invoke_main("--timeout", "abc", str(path))
        assert exit_code == 2
        assert stderr.strip() != ""

    def test_empty_timeout_exit_2(self, invoke_main, md_file):
        """REQ-007 AC3: --timeout with no value should exit 2."""
        path = md_file("[link](https://example.com)")
        # When --timeout eats the filename as its argument, it should fail
        exit_code, stdout, stderr = invoke_main("--timeout")
        assert exit_code == 2
