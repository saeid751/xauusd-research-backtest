"""Regression tests for raw-file range selection in the XAUUSD downloader."""
from datetime import date
from pathlib import Path

from scripts.download_xauusd import _file_overlaps_range


def test_malformed_calendar_dates_are_kept_for_audit():
    path = Path("xauusd-m1-bid-2025-13-01-2025-14-01.csv")
    assert _file_overlaps_range(path, date(2025, 1, 1), date(2025, 2, 1))


def test_reversed_filename_window_is_kept_for_audit():
    path = Path("xauusd-m1-bid-2025-02-01-2025-01-01.csv")
    assert _file_overlaps_range(path, date(2025, 1, 1), date(2025, 2, 1))


def test_valid_non_overlapping_file_is_excluded():
    path = Path("xauusd-m1-bid-2024-12-01-2025-01-01.csv")
    assert not _file_overlaps_range(path, date(2025, 1, 1), date(2025, 2, 1))
