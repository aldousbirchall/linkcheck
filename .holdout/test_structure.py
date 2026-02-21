"""Structural tests for the linkcheck package.

Verifies that the package can be imported and invoked as expected,
without testing internal implementation details.
"""

import io
import subprocess
import sys
from contextlib import redirect_stdout, redirect_stderr

import pytest


class TestPackageStructure:
    """Verify the package is properly structured for CLI invocation."""

    def test_module_invocable(self):
        """The package can be invoked via python -m linkcheck."""
        result = subprocess.run(
            [sys.executable, "-m", "linkcheck", "--help"],
            capture_output=True, text=True, timeout=10,
        )
        # --help should exit 0 (argparse convention) or at minimum not crash
        assert result.returncode in (0, 2)
        # Should produce some output (help text or usage error)
        assert result.stdout.strip() != "" or result.stderr.strip() != ""

    def test_main_function_importable(self):
        """The main() function can be imported from linkcheck.cli."""
        from linkcheck.cli import main
        assert callable(main)

    def test_main_returns_int(self):
        """main() returns an integer exit code."""
        from linkcheck.cli import main
        out = io.StringIO()
        err = io.StringIO()
        with redirect_stdout(out), redirect_stderr(err):
            result = main([])
        assert isinstance(result, int)
        assert result == 2

    def test_no_args_prints_usage(self):
        """Invoking with no arguments prints usage information to stderr."""
        result = subprocess.run(
            [sys.executable, "-m", "linkcheck"],
            capture_output=True, text=True, timeout=10,
        )
        assert result.returncode == 2
        assert result.stderr.strip() != ""

    def test_help_flag(self):
        """--help produces help text and exits 0."""
        result = subprocess.run(
            [sys.executable, "-m", "linkcheck", "--help"],
            capture_output=True, text=True, timeout=10,
        )
        assert result.returncode == 0
        output_lower = result.stdout.lower()
        assert "usage" in output_lower or "linkcheck" in output_lower
