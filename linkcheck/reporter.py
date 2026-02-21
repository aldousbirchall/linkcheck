"""Output formatting for check results."""
from __future__ import annotations

from linkcheck import CheckResult, ExtractedURL


def format_results(
    file_paths: list[str],
    extracted: list[ExtractedURL],
    results: dict[str, CheckResult],
    verbose: bool = False,
) -> list[str]:
    """Format check results as output lines."""
    raise NotImplementedError


def format_summary(total_urls: int, total_files: int, broken_count: int) -> str:
    """Format the summary line."""
    raise NotImplementedError
