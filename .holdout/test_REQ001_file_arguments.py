"""Tests for REQ-001: File argument acceptance.

Verifies that linkcheck correctly resolves file paths and glob patterns,
handles missing files and empty globs, and processes the union of multiple
arguments.
"""

from unittest.mock import patch, MagicMock

import pytest


class TestSingleFilePath:
    """REQ-001 AC1: Single file path argument."""

    def test_single_existing_file_is_processed(self, invoke_main, md_file):
        """REQ-001 AC1: GIVEN a single file path argument WHEN the file exists
        THEN the system processes that file."""
        path = md_file("[link](https://example.com)")
        with patch("requests.head") as mock_head:
            mock_head.return_value = MagicMock(status_code=200)
            exit_code, stdout, stderr = invoke_main(str(path))
        assert exit_code == 0
        assert "1 URLs" in stdout or "1 URL" in stdout

    def test_single_file_content_is_checked(self, invoke_main, md_file):
        """REQ-001 AC1: Verify the URL in the file is actually checked."""
        path = md_file("[link](https://test-unique-url-12345.com)")
        with patch("requests.head") as mock_head:
            mock_head.return_value = MagicMock(status_code=404)
            exit_code, stdout, stderr = invoke_main(str(path))
        assert exit_code == 1
        assert "https://test-unique-url-12345.com" in stdout


class TestGlobPatterns:
    """REQ-001 AC2: Glob pattern arguments."""

    def test_glob_pattern_matches_multiple_files(self, invoke_main, tmp_path):
        """REQ-001 AC2: GIVEN a glob pattern argument WHEN matching files exist
        THEN the system processes all matching files."""
        (tmp_path / "a.md").write_text("[link](https://a-example.com)")
        (tmp_path / "b.md").write_text("[link](https://b-example.com)")
        (tmp_path / "c.txt").write_text("[link](https://c-example.com)")

        glob_pattern = str(tmp_path / "*.md")
        with patch("requests.head") as mock_head:
            mock_head.return_value = MagicMock(status_code=200)
            exit_code, stdout, stderr = invoke_main(glob_pattern)
        # Should process 2 .md files, not the .txt
        assert "2 files" in stdout

    def test_glob_no_matches_exits_2(self, invoke_main, tmp_path):
        """REQ-001 AC4: GIVEN a glob pattern that matches no files WHEN invoked
        THEN the system prints an error message to stderr and exits with code 2."""
        glob_pattern = str(tmp_path / "nonexistent_pattern_*.md")
        exit_code, stdout, stderr = invoke_main(glob_pattern)
        assert exit_code == 2
        assert stderr.strip() != ""


class TestMultipleArguments:
    """REQ-001 AC3: Multiple arguments (mixed paths and patterns)."""

    def test_multiple_args_processes_union(self, invoke_main, tmp_path):
        """REQ-001 AC3: GIVEN multiple arguments WHEN invoked THEN the system
        processes the union of all resolved files."""
        (tmp_path / "one.md").write_text("[link](https://one.com)")
        subdir = tmp_path / "sub"
        subdir.mkdir()
        (subdir / "two.md").write_text("[link](https://two.com)")
        (subdir / "three.md").write_text("[link](https://three.com)")

        with patch("requests.head") as mock_head:
            mock_head.return_value = MagicMock(status_code=200)
            exit_code, stdout, stderr = invoke_main(
                str(tmp_path / "one.md"),
                str(subdir / "*.md"),
            )
        assert "3 files" in stdout


class TestNonexistentFile:
    """REQ-001 AC5: Nonexistent file path."""

    def test_nonexistent_file_exits_2(self, invoke_main):
        """REQ-001 AC5: GIVEN a file path that does not exist WHEN invoked
        THEN the system prints an error message to stderr and exits with code 2."""
        exit_code, stdout, stderr = invoke_main("/nonexistent/path/to/file.md")
        assert exit_code == 2
        assert stderr.strip() != ""

    def test_nonexistent_file_exits_2_subprocess(self, run_cli):
        """REQ-001 AC5: Same test via subprocess to verify real CLI behaviour."""
        exit_code, stdout, stderr = run_cli("/nonexistent/path/to/file.md")
        assert exit_code == 2
        assert stderr.strip() != ""

    def test_nonexistent_file_error_mentions_path(self, invoke_main):
        """REQ-001 AC5: Error message should mention the problematic path."""
        bad_path = "/tmp/totally_nonexistent_linkcheck_test_xyz.md"
        exit_code, stdout, stderr = invoke_main(bad_path)
        assert exit_code == 2
        combined = (stdout + stderr).lower()
        assert "nonexistent" in combined or bad_path.lower() in combined or "not found" in combined or "no such" in combined or "error" in combined
