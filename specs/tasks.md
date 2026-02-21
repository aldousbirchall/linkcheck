# Task Breakdown: linkcheck

## Dependency Graph

```
TASK-001 (Scaffolding)
   |
   +---> TASK-002 (CLI argument parsing)
   |        |
   +---> TASK-003 (Scanner)
   |        |
   |        v
   |     TASK-004 (Checker) <--- depends on TASK-003 for data types
   |        |
   |        v
   +---> TASK-005 (CLI orchestration) <--- depends on TASK-002, TASK-003, TASK-004
   |        |
   +---> TASK-006 (Reporter) <--- depends on TASK-003, TASK-004 for data types
            |
            v
         TASK-007 (Integration) <--- depends on TASK-005, TASK-006
```

## Critical Path

TASK-001 -> TASK-003 -> TASK-004 -> TASK-005 -> TASK-007

TASK-002 and TASK-006 can be developed in parallel with the critical path, merging at TASK-005 and TASK-007 respectively.

## Tasks

### TASK-001: Project scaffolding
- **Component**: All
- **Files**: `linkcheck/__init__.py`, `linkcheck/__main__.py`, `linkcheck/cli.py`, `linkcheck/scanner.py`, `linkcheck/checker.py`, `linkcheck/reporter.py`, `tests/__init__.py`, `tests/conftest.py`, `Makefile`, `requirements.txt`, `setup.py`
- **Dependencies**: None
- **Acceptance Criteria**:
  - Directory structure matches design.md package structure
  - `pip install -e .` succeeds
  - `python -m linkcheck --help` runs without error (may show placeholder help text)
  - `make test` runs pytest (may show 0 tests collected)
  - `requirements.txt` lists `requests` as a runtime dependency
  - Makefile has targets: `test`, `lint`, `install`
- **Complexity**: S

### TASK-002: CLI argument parsing
- **Component**: CLI
- **Files**: `linkcheck/cli.py`
- **Dependencies**: TASK-001
- **Acceptance Criteria**:
  - `resolve_files` expands glob patterns via `glob.glob` and returns a sorted, deduplicated list of paths
  - `resolve_files` raises `SystemExit(2)` for nonexistent literal paths
  - `resolve_files` raises `SystemExit(2)` for glob patterns matching zero files
  - argparse configuration accepts `--timeout` (float, default 10), `--verbose` (flag), and one or more positional arguments
  - `--timeout abc` causes exit code 2 with error to stderr
  - No positional arguments causes exit code 2 with error to stderr
  - Tests cover: single file, glob pattern, multiple arguments, nonexistent file, empty glob, invalid timeout, missing arguments
- **Complexity**: S

### TASK-003: Scanner - URL extraction from markdown
- **Component**: Scanner
- **Files**: `linkcheck/scanner.py`
- **Dependencies**: TASK-001
- **Acceptance Criteria**:
  - `extract_urls` returns `list[ExtractedURL]` with correct `url`, `file_path`, and `line_number` for each match
  - Extracts URLs from inline links `[text](https://example.com)`
  - Extracts raw URLs `https://example.com` not inside link syntax
  - Does not extract non-HTTP URLs (e.g., `ftp://`, `mailto:`)
  - Does not double-count a URL that appears as both an inline link and would match the raw URL pattern
  - Preserves query strings, fragments, and path components in extracted URLs
  - Returns empty list for empty files
  - Returns empty list for files with no URLs
  - Correctly reports line numbers (1-indexed)
  - Raises `FileNotFoundError` for nonexistent paths
  - Tests cover: inline link, raw URL, mixed content, no URLs, empty file, non-HTTP scheme, URL with query/fragment, multiple URLs on same line, nonexistent file
- **Complexity**: M

### TASK-004: Checker - HTTP URL validation
- **Component**: Checker
- **Files**: `linkcheck/checker.py`
- **Dependencies**: TASK-001, TASK-003 (for `ExtractedURL` type)
- **Acceptance Criteria**:
  - `check_url` sends HEAD request and returns `CheckResult` with `is_broken=False` for status < 400
  - `check_url` falls back to GET when HEAD returns 405, and uses the GET response status
  - `check_url` follows up to 5 redirects
  - `check_url` returns `is_broken=True` with error description for: timeout, connection error, DNS failure, SSL error, too many redirects
  - `check_url` returns `is_broken=True` with error description for malformed URLs (does not raise)
  - `check_url` applies the configured timeout to the request
  - `check_url` sets a `User-Agent` header
  - `check_urls` deduplicates by URL string: given N `ExtractedURL` objects with the same URL, exactly one HTTP request is made
  - `check_urls` returns a dict mapping URL string to `CheckResult`
  - Tests use mocked HTTP responses (no real network calls in unit tests). Tests cover: 200 OK, 404, 405 fallback to GET (200), 405 fallback to GET (404), redirect chain, too many redirects, timeout, connection error, SSL error, malformed URL, deduplication
- **Complexity**: M

### TASK-005: CLI orchestration and exit codes
- **Component**: CLI
- **Files**: `linkcheck/cli.py`, `linkcheck/__main__.py`
- **Dependencies**: TASK-002, TASK-003, TASK-004
- **Acceptance Criteria**:
  - `main()` wires together: resolve_files -> extract_urls -> check_urls -> format_results -> print -> exit
  - Returns exit code 0 when all URLs are valid
  - Returns exit code 1 when any URL is broken
  - Returns exit code 2 on usage errors (caught by argparse or resolve_files)
  - Passes `--timeout` value to `check_urls`
  - Passes `--verbose` flag to `format_results`
  - `__main__.py` calls `sys.exit(main())`
  - Tests cover: all-valid run (exit 0), broken link run (exit 1), usage error (exit 2), timeout passthrough, verbose passthrough
- **Complexity**: M

### TASK-006: Reporter - output formatting
- **Component**: Reporter
- **Files**: `linkcheck/reporter.py`
- **Dependencies**: TASK-001, TASK-003, TASK-004 (for data types)
- **Acceptance Criteria**:
  - `format_results` in non-verbose mode returns lines only for files with broken links, listing only broken URLs
  - `format_results` in verbose mode returns lines for all files, listing all URLs with status
  - Broken links formatted as: `  [BROKEN] <url> (<status_code or error>)`
  - Valid links (verbose) formatted as: `  [  OK  ] <url> (<status_code>)`
  - File headers formatted as: `<file_path>:`
  - Files with no broken links produce no output in non-verbose mode
  - `format_summary` returns string in exact format: `Checked N URLs in M files: X broken`
  - A file scanned but containing zero URLs still counts toward M in the summary
  - When the same URL appears in multiple files, it counts once toward N (unique URLs) but the broken report appears under each file
  - Tests cover: single file with broken link, multiple files, verbose mode, non-verbose mode, summary format with various counts, file with no URLs, duplicate URL across files
- **Complexity**: S

### TASK-007: Integration testing
- **Component**: All
- **Files**: `tests/test_integration.py`
- **Dependencies**: TASK-005, TASK-006
- **Acceptance Criteria**:
  - End-to-end test: invoke `main()` with a temp markdown file containing a known-broken URL (mocked), verify exit code 1 and correct output
  - End-to-end test: invoke `main()` with a temp markdown file containing only valid URLs (mocked), verify exit code 0
  - End-to-end test: invoke with `--verbose`, verify valid URLs appear in output
  - End-to-end test: invoke with `--timeout 5`, verify timeout is passed through
  - End-to-end test: invoke with nonexistent file, verify exit code 2
  - End-to-end test: invoke with glob pattern matching temp files, verify all matched files are processed
  - End-to-end test: two files sharing a duplicate URL, verify single HTTP request and correct per-file reporting
  - Summary line is always the last line of stdout
  - All tests use mocked HTTP (no real network calls)
- **Complexity**: M
