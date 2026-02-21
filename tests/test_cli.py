"""Tests for CLI argument parsing and file resolution."""
from __future__ import annotations

import os

import pytest

from linkcheck.cli import main, resolve_files


class TestResolveFiles:
    """Tests for resolve_files function."""

    def test_literal_path(self, md_file):
        """Literal file path is returned as-is."""
        path = md_file("# test")
        result = resolve_files([path])
        assert result == [path]

    def test_glob_pattern(self, md_file, tmp_dir):
        """Glob patterns expand to matching files."""
        md_file("# a", "a.md")
        md_file("# b", "b.md")
        pattern = os.path.join(tmp_dir, "*.md")
        result = resolve_files([pattern])
        assert len(result) == 2
        assert all(p.endswith(".md") for p in result)

    def test_sorted_output(self, md_file, tmp_dir):
        """Results are sorted."""
        md_file("", "z.md")
        md_file("", "a.md")
        md_file("", "m.md")
        pattern = os.path.join(tmp_dir, "*.md")
        result = resolve_files([pattern])
        assert result == sorted(result)

    def test_deduplicated(self, md_file):
        """Duplicate paths are removed."""
        path = md_file("# test")
        result = resolve_files([path, path])
        assert result == [path]

    def test_nonexistent_literal_exits(self):
        """Nonexistent literal path causes SystemExit(2)."""
        with pytest.raises(SystemExit) as exc_info:
            resolve_files(["/nonexistent/file.md"])
        assert exc_info.value.code == 2

    def test_empty_glob_exits(self, tmp_dir):
        """Glob pattern matching zero files causes SystemExit(2)."""
        pattern = os.path.join(tmp_dir, "*.nonexistent")
        with pytest.raises(SystemExit) as exc_info:
            resolve_files([pattern])
        assert exc_info.value.code == 2


class TestMainArgParsing:
    """Tests for main() argument parsing behaviour."""

    def test_no_args_returns_2(self):
        """No positional arguments returns exit code 2."""
        assert main([]) == 2

    def test_invalid_timeout_returns_2(self, md_file):
        """Non-numeric --timeout returns exit code 2."""
        path = md_file("# test")
        result = main(["--timeout", "abc", path])
        assert result == 2

    def test_negative_timeout_returns_2(self, md_file):
        """Negative --timeout returns exit code 2."""
        path = md_file("# test")
        result = main(["--timeout", "-1", path])
        assert result == 2

    def test_zero_timeout_returns_2(self, md_file):
        """Zero --timeout returns exit code 2."""
        path = md_file("# test")
        result = main(["--timeout", "0", path])
        assert result == 2

    def test_inf_timeout_returns_2(self, md_file):
        """Infinite --timeout returns exit code 2."""
        path = md_file("# test")
        result = main(["--timeout", "inf", path])
        assert result == 2

    def test_help_returns_0(self):
        """--help returns exit code 0."""
        result = main(["--help"])
        assert result == 0

    def test_nonexistent_file_returns_2(self):
        """Nonexistent file returns exit code 2."""
        result = main(["/nonexistent/path.md"])
        assert result == 2
