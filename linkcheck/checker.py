"""HTTP URL validation."""
from __future__ import annotations

import requests

from linkcheck import CheckResult, ExtractedURL

_USER_AGENT = "linkcheck/1.0"
_MAX_REDIRECTS = 5


def _make_session() -> requests.Session:
    """Create a configured requests session."""
    session = requests.Session()
    session.max_redirects = _MAX_REDIRECTS
    session.headers["User-Agent"] = _USER_AGENT
    return session


def check_url(url: str, timeout: float = 10) -> CheckResult:
    """Check a single URL by sending an HTTP HEAD request.

    Falls back to GET if HEAD returns 405.
    Follows up to 5 redirects.

    Args:
        url: The URL to check.
        timeout: Per-request timeout in seconds.

    Returns:
        CheckResult with is_broken=False if the final status is < 400,
        is_broken=True otherwise or on connection error.
    """
    session = _make_session()

    try:
        response = session.head(
            url,
            allow_redirects=True,
            timeout=timeout,
        )

        # Fall back to GET if HEAD returns 405 Method Not Allowed
        if response.status_code == 405:
            response = session.get(
                url,
                allow_redirects=True,
                timeout=timeout,
            )

        is_broken = response.status_code >= 400
        error = str(response.status_code) if is_broken else None

        return CheckResult(
            url=url,
            is_broken=is_broken,
            status_code=response.status_code,
            error=error,
        )

    except requests.exceptions.SSLError:
        # SSLError is a subclass of ConnectionError, so must be caught first
        return CheckResult(
            url=url,
            is_broken=True,
            status_code=None,
            error="SSL Error",
        )
    except requests.ConnectionError:
        return CheckResult(
            url=url,
            is_broken=True,
            status_code=None,
            error="Connection Error",
        )
    except requests.Timeout:
        return CheckResult(
            url=url,
            is_broken=True,
            status_code=None,
            error="Timeout",
        )
    except requests.TooManyRedirects:
        return CheckResult(
            url=url,
            is_broken=True,
            status_code=None,
            error="Too Many Redirects",
        )
    except requests.exceptions.MissingSchema:
        return CheckResult(
            url=url,
            is_broken=True,
            status_code=None,
            error="Invalid URL",
        )
    except requests.exceptions.InvalidURL:
        return CheckResult(
            url=url,
            is_broken=True,
            status_code=None,
            error="Invalid URL",
        )


def check_urls(
    urls: list[ExtractedURL], timeout: float = 10
) -> dict[str, CheckResult]:
    """Check a list of URLs, deduplicating by URL string.

    Args:
        urls: All extracted URLs across all files.
        timeout: Per-request timeout in seconds.

    Returns:
        Dict mapping URL string to CheckResult. Each unique URL is checked
        exactly once.
    """
    results: dict[str, CheckResult] = {}

    for extracted in urls:
        if extracted.url not in results:
            results[extracted.url] = check_url(extracted.url, timeout=timeout)

    return results
