"""Property-based tests using Hypothesis.

These tests generate diverse random inputs to guard against hardcoded outputs,
return-true implementations, and special-cased known test inputs.
"""

import io
import string
from contextlib import redirect_stdout, redirect_stderr
from unittest.mock import patch, MagicMock

import pytest
from hypothesis import given, settings, assume, HealthCheck
from hypothesis import strategies as st


# --- Strategies ---

def url_strategy():
    """Generate diverse HTTP/HTTPS URLs."""
    schemes = st.sampled_from(["http", "https"])
    tlds = st.sampled_from([".com", ".org", ".net", ".io", ".dev", ".co.uk", ".example"])
    subdomains = st.text(
        alphabet=string.ascii_lowercase + string.digits,
        min_size=3, max_size=15
    ).filter(lambda s: len(s) > 0 and s[0].isalpha())
    paths = st.text(
        alphabet=string.ascii_lowercase + string.digits + "-_/",
        min_size=0, max_size=30
    )
    return st.builds(
        lambda scheme, sub, tld, path: f"{scheme}://{sub}{tld}/{path}".rstrip("/"),
        schemes, subdomains, tlds, paths,
    )


def markdown_inline_link_strategy():
    """Generate markdown inline links with random URLs."""
    link_text = st.text(
        alphabet=string.ascii_letters + string.digits + " ",
        min_size=1, max_size=20
    )
    return st.builds(
        lambda text, url: f"[{text}]({url})",
        link_text, url_strategy(),
    )


def _invoke(argv):
    """Helper: run main() in-process, return (exit_code, stdout, stderr)."""
    from linkcheck.cli import main
    out = io.StringIO()
    err = io.StringIO()
    with redirect_stdout(out), redirect_stderr(err):
        exit_code = main(list(argv))
    return exit_code, out.getvalue(), err.getvalue()


# --- Property-based tests ---

class TestURLExtractionProperties:
    """Property-based tests for REQ-002: URL extraction."""

    @given(url=url_strategy())
    @settings(
        max_examples=50,
        suppress_health_check=[HealthCheck.function_scoped_fixture],
    )
    def test_any_http_url_in_inline_link_is_extracted(self, url, tmp_path):
        """REQ-002: Any HTTP/HTTPS URL inside [text](url) should be extracted."""
        md_content = f"[link]({url})"
        filepath = tmp_path / "test_prop.md"
        filepath.write_text(md_content)

        mock_session = MagicMock()
        mock_session.head.return_value = MagicMock(status_code=200)
        with patch("linkcheck.checker._make_session", return_value=mock_session):
            exit_code, stdout, stderr = _invoke(["--verbose", str(filepath)])
        assert url in stdout, f"URL {url} was not found in output"

    @given(url=url_strategy())
    @settings(
        max_examples=50,
        suppress_health_check=[HealthCheck.function_scoped_fixture],
    )
    def test_any_raw_http_url_is_extracted(self, url, tmp_path):
        """REQ-002: Any raw HTTP/HTTPS URL in text should be extracted."""
        md_content = f"Visit {url} for more."
        filepath = tmp_path / "test_raw_prop.md"
        filepath.write_text(md_content)

        mock_session = MagicMock()
        mock_session.head.return_value = MagicMock(status_code=200)
        with patch("linkcheck.checker._make_session", return_value=mock_session):
            exit_code, stdout, stderr = _invoke(["--verbose", str(filepath)])
        # The URL (or at least the scheme+host portion) should appear
        assert url in stdout or url.split("/")[2] in stdout

    @given(scheme=st.sampled_from(["ftp", "ssh", "mailto", "file", "telnet"]))
    @settings(
        max_examples=20,
        suppress_health_check=[HealthCheck.function_scoped_fixture],
    )
    def test_non_http_schemes_never_extracted(self, scheme, tmp_path):
        """REQ-002 AC3: Non-HTTP schemes should never be extracted."""
        url = f"{scheme}://example.com/resource"
        md_content = f"[link]({url})"
        filepath = tmp_path / "test_scheme_prop.md"
        filepath.write_text(md_content)

        exit_code, stdout, stderr = _invoke(["--verbose", str(filepath)])
        assert url not in stdout


class TestExitCodeProperties:
    """Property-based tests for REQ-006: Exit codes."""

    @given(status=st.sampled_from([200, 201, 204]))
    @settings(
        max_examples=20,
        suppress_health_check=[HealthCheck.function_scoped_fixture],
    )
    def test_any_2xx_means_exit_0(self, status, tmp_path):
        """REQ-006 AC1 / REQ-003: Any 2xx HEAD response means exit 0."""
        filepath = tmp_path / "test_2xx.md"
        filepath.write_text("[link](https://any-2xx.example.com)")

        mock_session = MagicMock()
        mock_session.head.return_value = MagicMock(status_code=status)
        with patch("linkcheck.checker._make_session", return_value=mock_session):
            exit_code, stdout, stderr = _invoke([str(filepath)])
        assert exit_code == 0

    @given(status=st.sampled_from([400, 401, 403, 404, 410, 500, 502, 503, 504]))
    @settings(
        max_examples=30,
        suppress_health_check=[HealthCheck.function_scoped_fixture],
    )
    def test_any_4xx_5xx_means_exit_1(self, status, tmp_path):
        """REQ-006 AC2 / REQ-005: Any >= 400 HEAD response means exit 1."""
        filepath = tmp_path / "test_err.md"
        filepath.write_text("[link](https://any-error.example.com)")

        mock_session = MagicMock()
        mock_session.head.return_value = MagicMock(status_code=status)
        with patch("linkcheck.checker._make_session", return_value=mock_session):
            exit_code, stdout, stderr = _invoke([str(filepath)])
        assert exit_code == 1


class TestBrokenReportingProperties:
    """Property-based tests for REQ-005: Broken link reporting."""

    @given(
        status=st.sampled_from([400, 401, 403, 404, 410, 500, 502, 503, 504]),
        url=url_strategy(),
    )
    @settings(
        max_examples=30,
        suppress_health_check=[HealthCheck.function_scoped_fixture],
    )
    def test_broken_url_always_shows_status_and_url(self, status, url, tmp_path):
        """REQ-005 AC1: Broken URLs always show the URL and status code."""
        filepath = tmp_path / "test_broken_prop.md"
        filepath.write_text(f"[link]({url})")

        mock_session = MagicMock()
        mock_session.head.return_value = MagicMock(status_code=status)
        with patch("linkcheck.checker._make_session", return_value=mock_session):
            exit_code, stdout, stderr = _invoke([str(filepath)])
        assert url in stdout
        assert str(status) in stdout


class TestSummaryProperties:
    """Property-based tests for REQ-011: Summary line."""

    @given(n_urls=st.integers(min_value=1, max_value=5))
    @settings(
        max_examples=20,
        suppress_health_check=[HealthCheck.function_scoped_fixture],
    )
    def test_summary_url_count_matches_unique_urls(self, n_urls, tmp_path):
        """REQ-011: Summary URL count matches the number of unique URLs in the file."""
        urls = [f"https://propurl{i}.example.com" for i in range(n_urls)]
        md_content = "\n".join(f"[link{i}]({url})" for i, url in enumerate(urls))
        filepath = tmp_path / "test_summary_prop.md"
        filepath.write_text(md_content)

        mock_session = MagicMock()
        mock_session.head.return_value = MagicMock(status_code=200)
        with patch("linkcheck.checker._make_session", return_value=mock_session):
            exit_code, stdout, stderr = _invoke([str(filepath)])

        last_line = stdout.strip().split("\n")[-1]
        assert f"Checked {n_urls} URLs in 1 files: 0 broken" == last_line


class TestDeduplicationProperties:
    """Property-based tests for REQ-010: Deduplication."""

    @given(n_files=st.integers(min_value=2, max_value=5))
    @settings(
        max_examples=10,
        suppress_health_check=[HealthCheck.function_scoped_fixture],
    )
    def test_same_url_in_n_files_checked_once(self, n_files, tmp_path):
        """REQ-010 AC1: Same URL across N files is checked exactly once."""
        url = "https://dedup-prop.example.com"
        paths = []
        for i in range(n_files):
            filepath = tmp_path / f"file_{i}.md"
            filepath.write_text(f"[link]({url})")
            paths.append(str(filepath))

        mock_session = MagicMock()
        mock_session.head.return_value = MagicMock(status_code=200)
        with patch("linkcheck.checker._make_session", return_value=mock_session):
            exit_code, stdout, stderr = _invoke(paths)

        # Should be exactly 1 HEAD call
        assert mock_session.head.call_count == 1
