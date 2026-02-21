"""URL extraction from markdown files."""
from __future__ import annotations

import re

from linkcheck import ExtractedURL

# Pattern for markdown inline links: [text](https://...)
_INLINE_LINK_RE = re.compile(r'\[([^\]]*)\]\((https?://[^\s\)]+)\)')

# Pattern for raw URLs: https://... appearing in text
_RAW_URL_RE = re.compile(r'https?://[^\s\)\]>]+')


def extract_urls(file_path: str) -> list[ExtractedURL]:
    """Read a markdown file and extract all HTTP/HTTPS URLs.

    Extracts from:
    - Markdown inline links: [text](https://...)
    - Raw URLs: https://... appearing in text

    Inline links take priority over raw URL matches to avoid double-counting.

    Args:
        file_path: Path to the markdown file.

    Returns:
        List of ExtractedURL objects. Empty list if the file contains no URLs.

    Raises:
        FileNotFoundError: If file_path does not exist.
        PermissionError: If file_path is not readable.
    """
    with open(file_path, "r") as f:
        lines = f.readlines()

    results = []

    for line_num, line in enumerate(lines, start=1):
        # Track character ranges consumed by inline links to avoid double-counting
        consumed_ranges = []

        # First pass: extract inline links
        for match in _INLINE_LINK_RE.finditer(line):
            url = match.group(2)
            consumed_ranges.append((match.start(2), match.end(2)))
            results.append(ExtractedURL(
                url=url,
                file_path=file_path,
                line_number=line_num,
            ))

        # Second pass: extract raw URLs, skipping those already covered by inline links
        for match in _RAW_URL_RE.finditer(line):
            url_start = match.start()
            url_end = match.end()

            # Skip if this match overlaps with any inline link URL
            is_consumed = any(
                url_start >= cr_start and url_end <= cr_end
                for cr_start, cr_end in consumed_ranges
            )
            if is_consumed:
                continue

            results.append(ExtractedURL(
                url=match.group(),
                file_path=file_path,
                line_number=line_num,
            ))

    return results
