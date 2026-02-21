"""Tests for REQ-006: Exit codes.

Verifies correct exit codes: 0 for all valid, 1 for any broken, 2 for usage errors.
"""

import requests
from unittest.mock import patch, MagicMock

import pytest


class TestExitCode0:
    """REQ-006 AC1: Exit code 0 when all links valid."""

    def test_all_valid_exit_0(self, invoke_main, md_file):
        """REQ-006 AC1: GIVEN all URLs return valid responses
        WHEN the run completes THEN the exit code is 0."""
        path = md_file("[a](https://a.com) [b](https://b.com)")
        with patch("requests.head") as mock_head:
            mock_head.return_value = MagicMock(status_code=200)
            exit_code, stdout, stderr = invoke_main(str(path))
        assert exit_code == 0

    def test_no_urls_exit_0(self, invoke_main, md_file):
        """REQ-006 AC1: File with no URLs should exit 0 (no broken links)."""
        path = md_file("Just plain text, no links here.")
        exit_code, stdout, stderr = invoke_main(str(path))
        assert exit_code == 0

    def test_empty_file_exit_0(self, invoke_main, md_file):
        """REQ-006 AC1: Empty file should exit 0."""
        path = md_file("")
        exit_code, stdout, stderr = invoke_main(str(path))
        assert exit_code == 0


class TestExitCode1:
    """REQ-006 AC2: Exit code 1 when any broken link found."""

    def test_one_broken_exit_1(self, invoke_main, md_file):
        """REQ-006 AC2: GIVEN at least one URL returns a broken response
        WHEN the run completes THEN the exit code is 1."""
        path = md_file("[link](https://broken.example.com)")
        with patch("requests.head") as mock_head:
            mock_head.return_value = MagicMock(status_code=404)
            exit_code, stdout, stderr = invoke_main(str(path))
        assert exit_code == 1

    def test_mixed_valid_and_broken_exit_1(self, invoke_main, md_file):
        """REQ-006 AC2: Mix of valid and broken links still exits 1."""
        path = md_file("[good](https://good.com) [bad](https://bad.com)")
        with patch("requests.head") as mock_head:
            def side_effect(url, **kwargs):
                resp = MagicMock()
                if "bad" in url:
                    resp.status_code = 500
                else:
                    resp.status_code = 200
                return resp
            mock_head.side_effect = side_effect
            exit_code, stdout, stderr = invoke_main(str(path))
        assert exit_code == 1

    def test_connection_error_exit_1(self, invoke_main, md_file):
        """REQ-006 AC2: Connection error counts as broken, exit 1."""
        path = md_file("[link](https://timeout.example.com)")
        with patch("requests.head") as mock_head:
            mock_head.side_effect = requests.exceptions.Timeout("timeout")
            exit_code, stdout, stderr = invoke_main(str(path))
        assert exit_code == 1


class TestExitCode2:
    """REQ-006 AC3-5: Exit code 2 for usage errors."""

    def test_no_arguments_exit_2(self, invoke_main):
        """REQ-006 AC3: GIVEN no positional arguments WHEN invoked
        THEN the exit code is 2."""
        exit_code, stdout, stderr = invoke_main()
        assert exit_code == 2

    def test_no_arguments_exit_2_subprocess(self, run_cli):
        """REQ-006 AC3: Same test via subprocess."""
        exit_code, stdout, stderr = run_cli()
        assert exit_code == 2

    def test_nonexistent_file_exit_2(self, invoke_main):
        """REQ-006 AC4: GIVEN a nonexistent file path argument
        WHEN invoked THEN the exit code is 2."""
        exit_code, stdout, stderr = invoke_main("/no/such/file.md")
        assert exit_code == 2

    def test_invalid_timeout_exit_2(self, invoke_main, md_file):
        """REQ-006 AC5: GIVEN an invalid value for --timeout
        WHEN invoked THEN the exit code is 2."""
        path = md_file("[link](https://example.com)")
        exit_code, stdout, stderr = invoke_main("--timeout", "abc", str(path))
        assert exit_code == 2

    def test_invalid_timeout_exit_2_subprocess(self, run_cli, md_file):
        """REQ-006 AC5: Same test via subprocess."""
        path = md_file("[link](https://example.com)")
        exit_code, stdout, stderr = run_cli("--timeout", "abc", str(path))
        assert exit_code == 2
