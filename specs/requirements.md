# Requirements Specification: linkcheck

## Overview

`linkcheck` is a Python command-line tool that scans one or more markdown files for HTTP/HTTPS URLs, checks each URL via HTTP HEAD request, and reports broken links. It accepts file paths or glob patterns as arguments and exits with an appropriate status code indicating success, failure, or usage error.

### CLI Usage

```
linkcheck [OPTIONS] FILE_OR_PATTERN [FILE_OR_PATTERN ...]

Options:
  --timeout SECONDS   Timeout per HTTP request (default: 10)
  --verbose           Show all checked URLs, not just broken ones

Arguments:
  FILE_OR_PATTERN     One or more file paths or glob patterns (e.g., README.md, docs/*.md)
```

## Glossary

| Term | Definition |
|---|---|
| **Markdown inline link** | A URL embedded in markdown link syntax: `[text](url)` |
| **Raw URL** | A bare HTTP/HTTPS URL appearing in text, not wrapped in markdown link syntax |
| **HTTP HEAD request** | An HTTP request method identical to GET except the server does not return a body; used to check URL validity without downloading content |
| **Broken link** | A URL that returns an HTTP status code >= 400, or that cannot be reached due to a connection error (timeout, DNS failure, SSL error, connection refused) |
| **Glob pattern** | A file path pattern using wildcards (e.g., `*.md`, `docs/**/*.md`) interpreted by Python's `glob.glob` |
| **Redirect** | An HTTP response with status 3xx that directs the client to a different URL |

## Requirements

### REQ-001: File argument acceptance
- **Priority**: Must
- **Type**: Functional
- **Statement**: When the user provides one or more file paths or glob patterns as positional arguments, the system shall resolve each to a list of files and process them.
- **Acceptance Criteria**:
  1. GIVEN a single file path argument WHEN the file exists THEN the system processes that file
  2. GIVEN a glob pattern argument (e.g., `docs/*.md`) WHEN matching files exist THEN the system processes all matching files
  3. GIVEN multiple arguments (mixed paths and patterns) WHEN invoked THEN the system processes the union of all resolved files
  4. GIVEN a glob pattern that matches no files WHEN invoked THEN the system prints an error message to stderr and exits with code 2
  5. GIVEN a file path that does not exist WHEN invoked THEN the system prints an error message to stderr and exits with code 2
- **Dependencies**: None

### REQ-002: URL extraction from markdown
- **Priority**: Must
- **Type**: Functional
- **Statement**: When processing a markdown file, the system shall extract all HTTP and HTTPS URLs, including those in inline link syntax `[text](url)` and raw URLs appearing in the text.
- **Acceptance Criteria**:
  1. GIVEN a markdown file containing `[example](https://example.com)` WHEN scanned THEN the URL `https://example.com` is extracted
  2. GIVEN a markdown file containing the raw text `https://example.com` not inside link syntax WHEN scanned THEN the URL `https://example.com` is extracted
  3. GIVEN a markdown file containing `[text](ftp://example.com)` WHEN scanned THEN the URL is not extracted (only http/https)
  4. GIVEN a markdown file containing `[text](https://example.com/path?q=1&r=2#frag)` WHEN scanned THEN the full URL including query and fragment is extracted
  5. GIVEN an empty markdown file WHEN scanned THEN zero URLs are extracted and no error occurs
  6. GIVEN a markdown file with no URLs WHEN scanned THEN zero URLs are extracted and no error occurs
- **Dependencies**: REQ-001

### REQ-003: HTTP HEAD request checking
- **Priority**: Must
- **Type**: Functional
- **Statement**: When a URL is checked, the system shall send an HTTP HEAD request to the URL.
- **Acceptance Criteria**:
  1. GIVEN a URL that responds to HEAD with status 200 WHEN checked THEN the URL is reported as valid
  2. GIVEN a URL that responds to HEAD with status 200 WHEN checked THEN only a HEAD request was sent (not GET)
- **Dependencies**: REQ-002

### REQ-004: GET fallback on 405
- **Priority**: Must
- **Type**: Functional
- **Statement**: When an HTTP HEAD request returns status 405 (Method Not Allowed), the system shall retry with an HTTP GET request.
- **Acceptance Criteria**:
  1. GIVEN a URL that returns 405 for HEAD but 200 for GET WHEN checked THEN the URL is reported as valid
  2. GIVEN a URL that returns 405 for HEAD and 404 for GET WHEN checked THEN the URL is reported as broken with status 404
- **Dependencies**: REQ-003

### REQ-005: Broken link reporting
- **Priority**: Must
- **Type**: Functional
- **Statement**: When a URL check results in an HTTP status >= 400 (after any fallback) or a connection error, the system shall report it as broken, including the file path, URL, and the HTTP status code or error description.
- **Acceptance Criteria**:
  1. GIVEN a URL returning HTTP 404 WHEN checked THEN the output includes the file path, the URL, and the status code 404
  2. GIVEN a URL that causes a connection timeout WHEN checked THEN the output includes the file path, the URL, and a description of the error (e.g., "Connection Timeout")
  3. GIVEN a URL that causes a DNS resolution failure WHEN checked THEN the output includes the file path, the URL, and a description of the error
  4. GIVEN a URL that causes an SSL error WHEN checked THEN the output includes the file path, the URL, and a description of the error
- **Dependencies**: REQ-003, REQ-004

### REQ-006: Exit codes
- **Priority**: Must
- **Type**: Functional
- **Statement**: The system shall exit with code 0 if all links are valid, code 1 if any broken links are found, and code 2 for usage errors.
- **Acceptance Criteria**:
  1. GIVEN all URLs in all files return valid responses WHEN the run completes THEN the exit code is 0
  2. GIVEN at least one URL returns a broken response WHEN the run completes THEN the exit code is 1
  3. GIVEN no positional arguments are provided WHEN invoked THEN the exit code is 2
  4. GIVEN a nonexistent file path argument WHEN invoked THEN the exit code is 2
  5. GIVEN an invalid value for --timeout (e.g., non-numeric) WHEN invoked THEN the exit code is 2
- **Dependencies**: REQ-001, REQ-005

### REQ-007: Timeout flag
- **Priority**: Must
- **Type**: Functional
- **Statement**: The system shall support a `--timeout` flag that sets the per-request timeout in seconds, defaulting to 10 seconds.
- **Acceptance Criteria**:
  1. GIVEN no --timeout flag WHEN a request is made THEN the request timeout is 10 seconds
  2. GIVEN `--timeout 5` WHEN a request is made THEN the request timeout is 5 seconds
  3. GIVEN `--timeout abc` WHEN invoked THEN the system exits with code 2 and prints a usage error
- **Dependencies**: REQ-003

### REQ-008: Verbose flag
- **Priority**: Must
- **Type**: Functional
- **Statement**: When the `--verbose` flag is provided, the system shall display all checked URLs with their status, not just broken ones.
- **Acceptance Criteria**:
  1. GIVEN --verbose and a file with two valid URLs WHEN the run completes THEN both URLs appear in the output with their status
  2. GIVEN no --verbose flag and a file with two valid URLs WHEN the run completes THEN neither valid URL appears in the per-file output (only the summary line)
  3. GIVEN --verbose and a file with one valid and one broken URL WHEN the run completes THEN both URLs appear in the output
- **Dependencies**: REQ-005

### REQ-009: Redirect following
- **Priority**: Must
- **Type**: Functional
- **Statement**: When an HTTP response is a redirect (3xx), the system shall follow up to 5 redirects.
- **Acceptance Criteria**:
  1. GIVEN a URL that redirects once to a 200 response WHEN checked THEN the URL is reported as valid
  2. GIVEN a URL that redirects 5 times to a 200 response WHEN checked THEN the URL is reported as valid
  3. GIVEN a URL that redirects more than 5 times WHEN checked THEN the URL is reported as broken with an appropriate error (e.g., "Too Many Redirects")
- **Dependencies**: REQ-003

### REQ-010: Duplicate URL deduplication
- **Priority**: Must
- **Type**: Functional
- **Statement**: When the same URL appears in multiple files, the system shall check it only once and reuse the result.
- **Acceptance Criteria**:
  1. GIVEN two files both containing `https://example.com` WHEN checked THEN exactly one HTTP request is made for that URL
  2. GIVEN two files both containing a broken URL WHEN checked THEN the broken URL is reported against both files
- **Dependencies**: REQ-002, REQ-003

### REQ-011: Summary line
- **Priority**: Must
- **Type**: Functional
- **Statement**: When the run completes, the system shall print a summary line to stdout in the format: `Checked N URLs in M files: X broken`
- **Acceptance Criteria**:
  1. GIVEN 3 unique URLs across 2 files with 1 broken WHEN the run completes THEN the last line of stdout is `Checked 3 URLs in 2 files: 1 broken`
  2. GIVEN 0 URLs in 1 file WHEN the run completes THEN the last line of stdout is `Checked 0 URLs in 1 files: 0 broken`
- **Dependencies**: REQ-005, REQ-010

### REQ-012: Malformed URL handling
- **Priority**: Should
- **Type**: Functional
- **Statement**: When a URL extracted from a markdown file is malformed (e.g., missing scheme, unresolvable), the system shall report it as broken with a descriptive error rather than crashing.
- **Acceptance Criteria**:
  1. GIVEN a markdown file containing `[text](https://)` WHEN checked THEN the URL is reported as broken with an error description, and the tool does not crash
  2. GIVEN a markdown file containing `[text](https://%%%invalid)` WHEN checked THEN the URL is reported as broken with an error description, and the tool does not crash
- **Dependencies**: REQ-002, REQ-005
