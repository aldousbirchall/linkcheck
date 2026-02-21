# Design Specification: linkcheck

## Architecture Overview

`linkcheck` follows a pipeline architecture with four components:

```
CLI (argument parsing)
 |
 v
Scanner (URL extraction)      -- per file
 |
 v
Checker (HTTP validation)     -- per unique URL
 |
 v
Reporter (output formatting)  -- per file + summary
```

Data flows linearly: the CLI resolves files, the Scanner extracts URLs, the Checker validates them, and the Reporter formats output. The Checker maintains a results cache keyed by URL to implement deduplication.

## Technology Decisions

| Decision | Choice | Rationale |
|---|---|---|
| Language | Python 3.9+ | Specified constraint |
| HTTP library | `requests` | Runtime dependency; reliable HEAD/GET, redirect control, timeout support |
| Argument parsing | `argparse` (stdlib) | Sufficient for the CLI surface; no external dependency needed |
| URL extraction | `re` (stdlib) | Regex-based extraction; no markdown parser needed for URL-only scanning |
| Glob expansion | `glob.glob` (stdlib) | Standard wildcard expansion |
| Testing | `pytest` | Specified constraint |
| Build | `make` | Specified constraint |

## Package Structure

```
linkcheck/
    __init__.py
    __main__.py          # Entry point: python -m linkcheck
    cli.py               # Argument parsing, file resolution, orchestration
    scanner.py           # URL extraction from markdown content
    checker.py           # HTTP URL validation
    reporter.py          # Output formatting
tests/
    __init__.py
    conftest.py          # Shared fixtures
    test_scanner.py
    test_checker.py
    test_reporter.py
    test_cli.py
    test_integration.py
Makefile
requirements.txt
setup.py               # or pyproject.toml
README.md
```

## Component Interfaces

### Data Types

```python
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
    status_code: Optional[int]    # None if connection error
    error: Optional[str]          # Human-readable error description, None if valid

@dataclass
class FileReport:
    """All check results for a single file."""
    file_path: str
    results: list[CheckResult]    # Only broken results unless verbose

@dataclass
class Summary:
    """Aggregate counts for the summary line."""
    total_urls: int
    total_files: int
    broken_count: int
```

### Scanner

**Module**: `linkcheck/scanner.py`

```python
def extract_urls(file_path: str) -> list[ExtractedURL]:
    """
    Read a markdown file and extract all HTTP/HTTPS URLs.

    Extracts from:
    - Markdown inline links: [text](https://...)
    - Raw URLs: https://... appearing in text

    Args:
        file_path: Path to the markdown file.

    Returns:
        List of ExtractedURL objects. Empty list if the file contains no URLs.

    Raises:
        FileNotFoundError: If file_path does not exist.
        PermissionError: If file_path is not readable.
    """
```

**URL extraction rules**:
- Match inline links via pattern: `\[([^\]]*)\]\((https?://[^\s\)]+)\)`
- Match raw URLs via pattern: `https?://[^\s\)\]>]+`
- Deduplicate within the regex pass: inline links take priority (avoid double-counting a URL that is both an inline link target and matched as a raw URL on the same line)
- Only http:// and https:// schemes are matched

### Checker

**Module**: `linkcheck/checker.py`

```python
def check_url(url: str, timeout: int = 10) -> CheckResult:
    """
    Check a single URL by sending an HTTP HEAD request.

    Falls back to GET if HEAD returns 405.
    Follows up to 5 redirects.

    Args:
        url: The URL to check.
        timeout: Per-request timeout in seconds.

    Returns:
        CheckResult with is_broken=False if the final status is < 400,
        is_broken=True otherwise or on connection error.
    """

def check_urls(urls: list[ExtractedURL], timeout: int = 10) -> dict[str, CheckResult]:
    """
    Check a list of URLs, deduplicating by URL string.

    Args:
        urls: All extracted URLs across all files.
        timeout: Per-request timeout in seconds.

    Returns:
        Dict mapping URL string to CheckResult. Each unique URL is checked
        exactly once.
    """
```

**HTTP behaviour**:
- Send HEAD request with `allow_redirects=True`, `max_redirects=5`, `timeout=timeout`
- If response status is 405, retry with GET using the same parameters
- If response status >= 400 (after any fallback), mark as broken
- On `requests.ConnectionError`, `requests.Timeout`, `requests.TooManyRedirects`, or `requests.SSLError`: mark as broken with a human-readable error string
- Set a `User-Agent` header to identify the tool (e.g., `linkcheck/1.0`)

### Reporter

**Module**: `linkcheck/reporter.py`

```python
def format_results(
    file_paths: list[str],
    extracted: list[ExtractedURL],
    results: dict[str, CheckResult],
    verbose: bool = False,
) -> list[str]:
    """
    Format check results as output lines.

    Args:
        file_paths: Ordered list of files that were scanned.
        extracted: All extracted URLs (preserves file association).
        results: URL-to-CheckResult mapping from checker.
        verbose: If True, include valid URLs in output.

    Returns:
        List of formatted output lines (without trailing newlines).
    """

def format_summary(total_urls: int, total_files: int, broken_count: int) -> str:
    """
    Format the summary line.

    Returns:
        String in format: "Checked N URLs in M files: X broken"
    """
```

**Output format**:

Non-verbose mode (broken links only):
```
docs/guide.md:
  [BROKEN] https://example.com/missing (404)
  [BROKEN] https://unreachable.invalid (Connection Error)
```

Verbose mode (all links):
```
docs/guide.md:
  [  OK  ] https://example.com (200)
  [BROKEN] https://example.com/missing (404)
```

Summary line (always printed, always last):
```
Checked 5 URLs in 2 files: 1 broken
```

Files with no broken links (and not in verbose mode) produce no per-file output.

### CLI

**Module**: `linkcheck/cli.py`

```python
def resolve_files(patterns: list[str]) -> list[str]:
    """
    Resolve file paths and glob patterns to a deduplicated, sorted list of file paths.

    Args:
        patterns: Positional arguments from the command line.

    Returns:
        Sorted list of unique file paths.

    Raises:
        SystemExit(2): If any pattern resolves to zero files, or if a
                        literal path does not exist.
    """

def main(argv: list[str] = None) -> int:
    """
    Entry point. Parse arguments, run pipeline, return exit code.

    Args:
        argv: Command-line arguments (defaults to sys.argv[1:]).

    Returns:
        Exit code: 0 (all valid), 1 (broken links found), 2 (usage error).
    """
```

**Entry point wiring** (`__main__.py`):
```python
import sys
from linkcheck.cli import main
sys.exit(main())
```

## Interface Contracts

### CLI usage
```
usage: linkcheck [--timeout SECONDS] [--verbose] FILE_OR_PATTERN [FILE_OR_PATTERN ...]
```

### Exit codes
| Code | Meaning |
|---|---|
| 0 | All URLs valid |
| 1 | One or more broken URLs |
| 2 | Usage error (no args, bad file path, invalid timeout) |

### Output contract
- Broken link lines go to **stdout**
- Error messages (usage errors, file-not-found) go to **stderr**
- Summary line goes to **stdout**, is always the last line printed
- In non-verbose mode, only broken links and the summary appear on stdout

### Error messages
| Condition | stderr message format |
|---|---|
| No arguments | `Error: No files specified. See --help for usage.` |
| File not found | `Error: File not found: <path>` |
| No glob matches | `Error: No files matched pattern: <pattern>` |
| Invalid timeout | `Error: --timeout must be a positive number` |

## Traceability Matrix

| Requirement | Component(s) | Task(s) |
|---|---|---|
| REQ-001: File argument acceptance | CLI (`resolve_files`) | TASK-002, TASK-005 |
| REQ-002: URL extraction from markdown | Scanner (`extract_urls`) | TASK-003 |
| REQ-003: HTTP HEAD request checking | Checker (`check_url`) | TASK-004 |
| REQ-004: GET fallback on 405 | Checker (`check_url`) | TASK-004 |
| REQ-005: Broken link reporting | Reporter (`format_results`), Checker | TASK-004, TASK-005 |
| REQ-006: Exit codes | CLI (`main`) | TASK-005 |
| REQ-007: Timeout flag | CLI (argparse), Checker (`check_url`) | TASK-004, TASK-005 |
| REQ-008: Verbose flag | CLI (argparse), Reporter (`format_results`) | TASK-005, TASK-006 |
| REQ-009: Redirect following | Checker (`check_url`) | TASK-004 |
| REQ-010: Duplicate URL deduplication | Checker (`check_urls`) | TASK-004 |
| REQ-011: Summary line | Reporter (`format_summary`) | TASK-006 |
| REQ-012: Malformed URL handling | Checker (`check_url`) | TASK-004 |
