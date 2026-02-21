"""Shared fixtures for linkcheck holdout tests.

All tests that need HTTP mocking use the in-process main() approach.
Subprocess-based tests (run_cli) are reserved for cases where no mocking
is needed (e.g., usage errors, missing files).
"""

import io
import subprocess
import sys
from contextlib import redirect_stdout, redirect_stderr
from pathlib import Path
from unittest.mock import MagicMock

import pytest


@pytest.fixture
def mock_http():
    """Patch linkcheck.checker._make_session to return a mock session.

    Yields the mock session so tests can configure:
        mock_http.head.return_value = MagicMock(status_code=200)
        mock_http.get.return_value = MagicMock(status_code=200)
        mock_http.head.side_effect = requests.Timeout()
    """
    from unittest.mock import patch
    mock_session = MagicMock()
    with patch("linkcheck.checker._make_session", return_value=mock_session):
        yield mock_session


@pytest.fixture
def tmp_dir(tmp_path):
    """Provide a temporary directory for test files."""
    return tmp_path


@pytest.fixture
def md_file(tmp_path):
    """Factory fixture: create a markdown file with given content.

    Usage:
        def test_example(md_file):
            path = md_file("some markdown content with [link](https://example.com)")
            # path is a Path object to the created .md file
    """
    counter = [0]

    def _create(content, filename=None):
        counter[0] += 1
        if filename is None:
            filename = f"test_{counter[0]}.md"
        filepath = tmp_path / filename
        filepath.parent.mkdir(parents=True, exist_ok=True)
        filepath.write_text(content)
        return filepath

    return _create


@pytest.fixture
def md_files(tmp_path):
    """Factory fixture: create multiple markdown files at once.

    Usage:
        def test_example(md_files):
            paths = md_files({
                "a.md": "content of a",
                "b.md": "content of b",
            })
            # paths is a dict of {name: Path}
    """
    def _create(file_dict):
        result = {}
        for name, content in file_dict.items():
            filepath = tmp_path / name
            filepath.parent.mkdir(parents=True, exist_ok=True)
            filepath.write_text(content)
            result[name] = filepath
        return result

    return _create


@pytest.fixture
def run_cli():
    """Run linkcheck CLI via subprocess. Returns (exit_code, stdout, stderr).

    Use ONLY for tests that do not require HTTP mocking (usage errors,
    missing files, --help, etc.). For tests that need mocked HTTP, use
    invoke_main instead.
    """
    def _run(*args, timeout=30):
        cmd = [sys.executable, "-m", "linkcheck"] + list(args)
        result = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            timeout=timeout,
        )
        return result.returncode, result.stdout, result.stderr

    return _run


@pytest.fixture
def invoke_main():
    """Run linkcheck main() in-process, capturing stdout/stderr.

    Returns (exit_code, stdout_str, stderr_str).

    This is the correct approach for tests that use unittest.mock.patch
    on requests.head/requests.get, since mocking must happen in the same
    process as the code under test.
    """
    def _run(*args):
        from linkcheck.cli import main
        argv = list(args)
        out = io.StringIO()
        err = io.StringIO()
        with redirect_stdout(out), redirect_stderr(err):
            exit_code = main(argv)
        return exit_code, out.getvalue(), err.getvalue()

    return _run


def make_head_response(status_code=200, headers=None):
    """Create a mock response object for requests.head()."""
    resp = MagicMock()
    resp.status_code = status_code
    resp.headers = headers or {}
    resp.is_redirect = 300 <= status_code < 400
    resp.url = ""
    return resp


def make_get_response(status_code=200, headers=None):
    """Create a mock response object for requests.get()."""
    resp = MagicMock()
    resp.status_code = status_code
    resp.headers = headers or {}
    resp.is_redirect = 300 <= status_code < 400
    resp.url = ""
    return resp
