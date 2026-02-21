"""HTTP URL validation."""
from __future__ import annotations

from linkcheck import CheckResult, ExtractedURL


def check_url(url: str, timeout: int = 10) -> CheckResult:
    """Check a single URL by sending an HTTP HEAD request."""
    raise NotImplementedError


def check_urls(urls: list[ExtractedURL], timeout: int = 10) -> dict[str, CheckResult]:
    """Check a list of URLs, deduplicating by URL string."""
    raise NotImplementedError
