"""CLI argument parsing and orchestration."""
from __future__ import annotations

import argparse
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


def resolve_files(patterns: list[str]) -> list[str]:
    """Resolve file paths and glob patterns to a deduplicated, sorted list."""
    raise NotImplementedError


def main(argv: list[str] = None) -> int:
    """Entry point. Parse arguments, run pipeline, return exit code."""
    parser = _build_parser()
    args = parser.parse_args(argv)

    if not args.files:
        print("Error: No files specified. See --help for usage.", file=sys.stderr)
        return 2

    raise NotImplementedError
