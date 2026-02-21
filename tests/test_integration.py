"""End-to-end integration tests with mocked HTTP."""
from __future__ import annotations

import os
from unittest.mock import MagicMock, patch

from linkcheck.cli import main


def _mock_response(status_code: int = 200):
    """Create a mock response object."""
    resp = MagicMock()
    resp.status_code = status_code
    return resp


class TestIntegrationValidRun:
    """Tests for successful run (exit 0)."""

    @patch("linkcheck.checker.requests.head")
    def test_all_valid_exit_0(self, mock_head, md_file, capsys):
        """All valid URLs returns exit code 0."""
        mock_head.return_value = _mock_response(200)
        path = md_file("Check [Example](https://example.com)")
        result = main([path])
        assert result == 0

    @patch("linkcheck.checker.requests.head")
    def test_summary_printed(self, mock_head, md_file, capsys):
        """Summary line is printed to stdout."""
        mock_head.return_value = _mock_response(200)
        path = md_file("[Link](https://example.com)")
        main([path])
        captured = capsys.readouterr()
        assert "Checked 1 URLs in 1 files: 0 broken" in captured.out

    @patch("linkcheck.checker.requests.head")
    def test_no_urls_exit_0(self, mock_head, md_file, capsys):
        """File with no URLs returns exit 0."""
        path = md_file("# Just a heading\nNo links here.")
        result = main([path])
        assert result == 0
        captured = capsys.readouterr()
        assert "Checked 0 URLs in 1 files: 0 broken" in captured.out


class TestIntegrationBrokenLinks:
    """Tests for broken links (exit 1)."""

    @patch("linkcheck.checker.requests.head")
    def test_broken_link_exit_1(self, mock_head, md_file):
        """Broken link returns exit code 1."""
        mock_head.return_value = _mock_response(404)
        path = md_file("[Bad](https://example.com/missing)")
        result = main([path])
        assert result == 1

    @patch("linkcheck.checker.requests.head")
    def test_broken_link_output(self, mock_head, md_file, capsys):
        """Broken link appears in stdout output."""
        mock_head.return_value = _mock_response(404)
        path = md_file("[Bad](https://example.com/missing)")
        main([path])
        captured = capsys.readouterr()
        assert "[BROKEN]" in captured.out
        assert "https://example.com/missing" in captured.out
        assert "404" in captured.out

    @patch("linkcheck.checker.requests.head")
    def test_broken_summary(self, mock_head, md_file, capsys):
        """Summary counts broken links."""
        mock_head.return_value = _mock_response(404)
        path = md_file(
            "[A](https://a.com)\n[B](https://b.com)"
        )
        main([path])
        captured = capsys.readouterr()
        assert "Checked 2 URLs in 1 files: 2 broken" in captured.out


class TestIntegrationVerbose:
    """Tests for verbose mode."""

    @patch("linkcheck.checker.requests.head")
    def test_verbose_shows_valid(self, mock_head, md_file, capsys):
        """Verbose mode shows valid URLs with [  OK  ]."""
        mock_head.return_value = _mock_response(200)
        path = md_file("[Link](https://example.com)")
        main(["--verbose", path])
        captured = capsys.readouterr()
        assert "[  OK  ]" in captured.out
        assert "https://example.com" in captured.out

    @patch("linkcheck.checker.requests.head")
    def test_verbose_mixed(self, mock_head, md_file, capsys):
        """Verbose shows both valid and broken."""
        def side_effect(url, **kwargs):
            if "good" in url:
                return _mock_response(200)
            return _mock_response(404)

        mock_head.side_effect = side_effect
        path = md_file(
            "https://good.com\nhttps://bad.com"
        )
        main(["--verbose", path])
        captured = capsys.readouterr()
        assert "[  OK  ]" in captured.out
        assert "[BROKEN]" in captured.out


class TestIntegrationTimeout:
    """Tests for timeout passthrough."""

    @patch("linkcheck.checker.requests.head")
    def test_timeout_passed(self, mock_head, md_file):
        """--timeout value is passed to HTTP requests."""
        mock_head.return_value = _mock_response(200)
        path = md_file("[Link](https://example.com)")
        main(["--timeout", "30", path])
        call_kwargs = mock_head.call_args[1]
        assert call_kwargs["timeout"] == 30


class TestIntegrationUsageErrors:
    """Tests for usage errors (exit 2)."""

    def test_nonexistent_file_exit_2(self):
        """Nonexistent file returns exit code 2."""
        result = main(["/nonexistent/path.md"])
        assert result == 2

    def test_no_args_exit_2(self):
        """No arguments returns exit code 2."""
        result = main([])
        assert result == 2


class TestIntegrationGlobPatterns:
    """Tests for glob pattern handling."""

    @patch("linkcheck.checker.requests.head")
    def test_glob_expands(self, mock_head, tmp_dir, md_file, capsys):
        """Glob patterns expand to matching files."""
        mock_head.return_value = _mock_response(200)
        md_file("[A](https://a.com)", "one.md")
        md_file("[B](https://b.com)", "two.md")
        pattern = os.path.join(tmp_dir, "*.md")
        result = main([pattern])
        assert result == 0
        captured = capsys.readouterr()
        assert "2 files" in captured.out


class TestIntegrationDuplicateUrls:
    """Tests for URL deduplication."""

    @patch("linkcheck.checker.requests.head")
    def test_duplicate_url_checked_once(self, mock_head, md_file, capsys):
        """Same URL in multiple places is checked only once."""
        mock_head.return_value = _mock_response(200)
        path = md_file(
            "https://example.com\nhttps://example.com\nhttps://example.com"
        )
        main([path])
        # HEAD should be called exactly once for the single unique URL
        assert mock_head.call_count == 1
        captured = capsys.readouterr()
        assert "Checked 1 URLs in 1 files: 0 broken" in captured.out

    @patch("linkcheck.checker.requests.head")
    def test_same_url_multiple_files(self, mock_head, md_file, tmp_dir, capsys):
        """Same URL across files counted once in total, reported per file."""
        mock_head.return_value = _mock_response(404)
        p1 = md_file("[Link](https://bad.com)", "a.md")
        p2 = md_file("[Link](https://bad.com)", "b.md")
        main([p1, p2])
        # URL checked once
        assert mock_head.call_count == 1
        captured = capsys.readouterr()
        # Reported under each file
        assert "a.md:" in captured.out
        assert "b.md:" in captured.out
        # Counted once in summary
        assert "Checked 1 URLs in 2 files: 1 broken" in captured.out


class TestIntegrationSummaryPosition:
    """Tests for summary line position."""

    @patch("linkcheck.checker.requests.head")
    def test_summary_is_last_line(self, mock_head, md_file, capsys):
        """Summary line is the last line of output."""
        mock_head.return_value = _mock_response(404)
        path = md_file("[Bad](https://example.com/404)")
        main([path])
        captured = capsys.readouterr()
        lines = captured.out.strip().split("\n")
        assert lines[-1].startswith("Checked ")
        assert "broken" in lines[-1]

    @patch("linkcheck.checker.requests.head")
    def test_summary_last_even_verbose(self, mock_head, md_file, capsys):
        """Summary is last line even in verbose mode."""
        mock_head.return_value = _mock_response(200)
        path = md_file("[Link](https://example.com)")
        main(["--verbose", path])
        captured = capsys.readouterr()
        lines = captured.out.strip().split("\n")
        assert lines[-1].startswith("Checked ")
