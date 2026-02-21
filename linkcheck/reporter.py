"""Output formatting for check results."""
from __future__ import annotations

from collections import defaultdict

from linkcheck import CheckResult, ExtractedURL


def format_results(
    file_paths: list[str],
    extracted: list[ExtractedURL],
    results: dict[str, CheckResult],
    verbose: bool = False,
) -> list[str]:
    """Format check results as output lines.

    Args:
        file_paths: Ordered list of files that were scanned.
        extracted: All extracted URLs (preserves file association).
        results: URL-to-CheckResult mapping from checker.
        verbose: If True, include valid URLs in output.

    Returns:
        List of formatted output lines (without trailing newlines).
    """
    # Group extracted URLs by file, preserving order within each file
    urls_by_file: dict[str, list[str]] = defaultdict(list)
    seen_per_file: dict[str, set] = defaultdict(set)

    for eu in extracted:
        if eu.url not in seen_per_file[eu.file_path]:
            urls_by_file[eu.file_path].append(eu.url)
            seen_per_file[eu.file_path].add(eu.url)

    lines = []

    for fp in file_paths:
        file_urls = urls_by_file.get(fp, [])
        file_lines = []

        for url in file_urls:
            result = results[url]
            if result.is_broken:
                if result.status_code is not None:
                    detail = str(result.status_code)
                else:
                    detail = result.error
                file_lines.append(f"  [BROKEN] {url} ({detail})")
            elif verbose:
                file_lines.append(f"  [  OK  ] {url} ({result.status_code})")

        if file_lines:
            lines.append(f"{fp}:")
            lines.extend(file_lines)

    return lines


def format_summary(total_urls: int, total_files: int, broken_count: int) -> str:
    """Format the summary line.

    Returns:
        String in format: "Checked N URLs in M files: X broken"
    """
    return f"Checked {total_urls} URLs in {total_files} files: {broken_count} broken"
