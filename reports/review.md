# Code Review Report: linkcheck

## Verdict
REJECT

## Summary

The implementation is well-structured, readable, and covers all 12 requirements in principle. However, it contains a critical runtime bug: `max_redirects` is passed as a keyword argument to `requests.head()` and `requests.get()`, where it is not a valid parameter. This causes a `TypeError` on every URL check in production. All 86 holdout tests pass only because they mock `requests.head`/`requests.get` at the function level, never exercising the real call signature.

## Issues

### Critical (blocks delivery)

**C-001: `max_redirects` is not a valid kwarg for `requests.head()` or `requests.get()`**

File: `/Users/aldousbirchall/Documents/AI Projects/projects/softwarefactory/builds/linkcheck/linkcheck/checker.py`, lines 34 and 44.

`requests.Session.request()` does not accept `max_redirects`. It is an attribute on the `Session` object (default 30). Passing it as a keyword argument raises `TypeError: request() got an unexpected keyword argument 'max_redirects'`.

This affects every code path that makes a real HTTP request. The tool is non-functional in production.

Fix: create a `requests.Session`, set `session.max_redirects = 5`, and use `session.head()` / `session.get()` instead of the module-level convenience functions. Or remove `max_redirects` and accept the library default of 30 redirects (weaker, but functional).

Note: this bug originates in the design spec (design.md line 162), which specifies `max_redirects=5` as a request parameter. The design error propagated faithfully into implementation.

### Major (should fix before delivery)

**C-002: Timeout truncated from float to int**

File: `linkcheck/checker.py` line 12 declares `timeout: int`. File: `linkcheck/cli.py` line 118 converts with `int(args.timeout)`.

The argparse `--timeout` parameter is declared as `type=float`, and `_validate_timeout` accepts any positive finite float. But `check_url` and `check_urls` declare `timeout: int`, and `main()` converts via `int()` which truncates. This means `--timeout 0.5` passes validation but becomes `timeout=0` (immediate timeout on every request). The `requests` library accepts float timeouts and they are meaningful for sub-second values.

Fix: change checker signatures to accept `float`, remove the `int()` cast in `main()`.

### Minor (cosmetic or non-blocking)

1. **Q-001: Unused data types.** `FileReport` and `Summary` dataclasses are defined in `__init__.py` (lines 26-37) but never instantiated anywhere. The reporter and CLI compute these values inline without using the data types. Dead code that should be removed or used.

2. **Q-002: Missing explicit encoding on `open()`.** `scanner.py` line 34 opens files with `open(file_path, "r")` without specifying `encoding="utf-8"`. On Python 3.9, the default encoding is platform-dependent (`locale.getpreferredencoding()`). For markdown files, UTF-8 is the reasonable assumption and should be explicit.

3. **S-001: No SSRF mitigation for internal network addresses.** The checker makes HTTP requests to any URL extracted from markdown, including `http://127.0.0.1`, `http://169.254.169.254` (cloud metadata endpoints), and RFC1918 addresses. The scanner's regex constrains to `http://` and `https://` schemes only (no `file://`, `gopher://` risk), but there is no blocklist for private IP ranges. For a local CLI tool this is low severity, but it is worth noting for environments where the tool might process untrusted markdown.

4. **Q-003: `glob.glob` does not support `**` recursive patterns by default.** `resolve_files` in `cli.py` uses `glob.glob(pattern)` without `recursive=True`. A pattern like `docs/**/*.md` would not match files in subdirectories. This is not a spec violation (the spec says "glob patterns" without specifying recursive), but users will reasonably expect `**` to work.

5. **Q-004: No `encoding` specification in `open()` call in scanner.** Same as Q-002 but worth explicit mention: if the file contains non-ASCII characters and the system locale is not UTF-8, the scanner may raise `UnicodeDecodeError` or silently produce wrong results.

## Dimension Scores

| Dimension | Score | Notes |
|---|---|---|
| Correctness | Fail | C-001 makes the tool crash on every real HTTP request. C-002 silently corrupts sub-second timeout values. |
| Security | Pass | URL extraction is scheme-limited to http/https. No injection vectors. SSRF risk (S-001) is low severity for a local CLI. |
| Quality | Pass | Clean module structure, good docstrings, sensible separation of concerns. Minor dead code (Q-001). |
| Completeness | Pass | All 12 requirements are addressed. Interface signatures match the design spec. Pipeline is wired correctly (modulo C-001). |
