"""URL extraction from markdown files."""
from __future__ import annotations

from linkcheck import ExtractedURL


def extract_urls(file_path: str) -> list[ExtractedURL]:
    """Read a markdown file and extract all HTTP/HTTPS URLs."""
    raise NotImplementedError
