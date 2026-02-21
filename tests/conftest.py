"""Shared test fixtures for linkcheck tests."""
from __future__ import annotations

import os
import tempfile

import pytest


@pytest.fixture
def tmp_dir():
    """Create a temporary directory for test files."""
    with tempfile.TemporaryDirectory() as d:
        yield d


@pytest.fixture
def md_file(tmp_dir):
    """Create a temporary markdown file with given content.

    Returns a factory function: md_file(content, filename="test.md") -> path
    """
    def _make(content: str, filename: str = "test.md") -> str:
        path = os.path.join(tmp_dir, filename)
        with open(path, "w") as f:
            f.write(content)
        return path
    return _make
