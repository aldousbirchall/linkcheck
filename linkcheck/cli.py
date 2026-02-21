"""CLI argument parsing and orchestration."""
from __future__ import annotations

import argparse
import glob
import math
import os
import sys


def _build_parser() -> argparse.ArgumentParser:
    """Build the argument parser."""
    parser = argparse.ArgumentParser(
        prog="linkcheck",
        description="Scan markdown files for broken HTTP/HTTPS links.",
    )
    parser.add_argument(
        "files",
        nargs="*",
        metavar="FILE_OR_PATTERN",
        help="Markdown files or glob patterns to check.",
    )
    parser.add_argument(
        "--timeout",
        type=float,
        default=10,
        help="Per-request timeout in seconds (default: 10).",
    )
    parser.add_argument(
        "--verbose",
        action="store_true",
        help="Show all URLs, not just broken ones.",
    )
    return parser


def _validate_timeout(value: float) -> float:
    """Validate timeout is a positive finite number."""
    if not math.isfinite(value) or value <= 0:
        print("Error: --timeout must be a positive number", file=sys.stderr)
        sys.exit(2)
    return value


def resolve_files(patterns: list[str]) -> list[str]:
    """Resolve file paths and glob patterns to a deduplicated, sorted list.

    Args:
        patterns: Positional arguments from the command line.

    Returns:
        Sorted list of unique file paths.

    Raises:
        SystemExit(2): If any pattern resolves to zero files, or if a
                        literal path does not exist.
    """
    resolved = set()

    for pattern in patterns:
        # Check if it's a literal path (no glob metacharacters)
        if any(c in pattern for c in "*?["):
            matches = glob.glob(pattern)
            if not matches:
                print(
                    f"Error: No files matched pattern: {pattern}",
                    file=sys.stderr,
                )
                sys.exit(2)
            resolved.update(matches)
        else:
            if not os.path.exists(pattern):
                print(f"Error: File not found: {pattern}", file=sys.stderr)
                sys.exit(2)
            resolved.add(pattern)

    return sorted(resolved)


def main(argv: list[str] = None) -> int:
    """Entry point. Parse arguments, run pipeline, return exit code.

    Args:
        argv: Command-line arguments (defaults to sys.argv[1:]).

    Returns:
        Exit code: 0 (all valid), 1 (broken links found), 2 (usage error).
    """
    parser = _build_parser()

    # Catch invalid --timeout values (non-numeric)
    try:
        args = parser.parse_args(argv)
    except SystemExit as e:
        # argparse exits with code 2 on parse errors
        return 2 if e.code != 0 else 0

    if not args.files:
        print("Error: No files specified. See --help for usage.", file=sys.stderr)
        return 2

    try:
        _validate_timeout(args.timeout)
        resolve_files(args.files)  # noqa: F841 - used in TASK-005
    except SystemExit:
        return 2

    # Full pipeline wiring will be added in TASK-005
    raise NotImplementedError
