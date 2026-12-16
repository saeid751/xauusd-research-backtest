"""Regression tests for ambiguous XAUUSD source CSV schemas."""
from scripts.download_xauusd import validate_csv_file


def test_validate_csv_rejects_duplicate_required_header(tmp_path):
    path = tmp_path / "xauusd-m1-bid-2025-01-01-2025-02-01.csv"
    path.write_text(
        "timestamp,open,high,low,close,close,volume,padding\n"
        "1736150400000,2600,2601,2599,2600,2600,1,xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx\n",
        encoding="utf-8",
    )
    valid, detail = validate_csv_file(path, min_rows=1)
    assert not valid
    assert detail == "CSV contains duplicate column names"


def test_validate_csv_rejects_blank_header(tmp_path):
    path = tmp_path / "xauusd-m1-bid-2025-01-01-2025-02-01.csv"
    path.write_text(
        "timestamp,open,high,low,close,,volume,padding\n"
        "1736150400000,2600,2601,2599,2600,2600,1,xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx\n",
        encoding="utf-8",
    )
    valid, detail = validate_csv_file(path, min_rows=1)
    assert not valid
    assert detail == "CSV contains blank column names"


def test_validate_csv_rejects_header_collision_after_whitespace_normalization(tmp_path):
    path = tmp_path / "xauusd-m1-bid-2025-01-01-2025-02-01.csv"
    path.write_text(
        "timestamp,open,high,low,close,close ,volume,padding\\n"
        "1736150400000,2600,2601,2599,2600,2600,1," + "x" * 220 + "\\n",
        encoding="utf-8",
    )
    valid, detail = validate_csv_file(path, min_rows=1)
    assert not valid
    assert detail == "CSV contains duplicate column names after whitespace/case normalization"


def test_validate_csv_rejects_whitespace_padded_header_name(tmp_path):
    path = tmp_path / "xauusd-m1-bid-2025-01-01-2025-02-01.csv"
    path.write_text(
        "timestamp,open,high,low,close, volume,padding\\n"
        "1736150400000,2600,2601,2599,2600,1," + "x" * 220 + "\\n",
        encoding="utf-8",
    )
    valid, detail = validate_csv_file(path, min_rows=1)
    assert not valid
    assert detail == "CSV column names contain leading or trailing whitespace"
