"""linkcheck - Scan markdown files for broken HTTP/HTTPS links."""
from __future__ import annotations

from dataclasses import dataclass
from typing import Optional


@dataclass
class ExtractedURL:
    """A URL found in a markdown file."""
    url: str
    file_path: str
    line_number: int


@dataclass
class CheckResult:
    """The result of checking a single URL."""
    url: str
    is_broken: bool
    status_code: Optional[int]
    error: Optional[str]


@dataclass
class FileReport:
    """All check results for a single file."""
    file_path: str
    results: list[CheckResult]


@dataclass
class Summary:
    """Aggregate counts for the summary line."""
    total_urls: int
    total_files: int
    broken_count: int
