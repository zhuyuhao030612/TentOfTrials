"""Regression tests for build.py utility functions."""
import tempfile
from pathlib import Path
from build import split_diagnostic_logd


def test_missing_logd_returns_empty_list():
    """split_diagnostic_logd should return [] for non-existent file."""
    with tempfile.TemporaryDirectory() as tmp:
        missing = Path(tmp) / "nonexistent.logd"
        result = split_diagnostic_logd(missing)
        assert result == [], f"Expected [], got {result}"


def test_empty_logd_returns_wrapped():
    """split_diagnostic_logd should return [path] for empty logd file."""
    with tempfile.TemporaryDirectory() as tmp:
        p = Path(tmp) / "empty.logd"
        p.write_bytes(b"")
        result = split_diagnostic_logd(p)
        assert result == [p]
