import importlib.util
import tempfile
import unittest
from datetime import date
from pathlib import Path
from unittest.mock import patch

import pandas as pd

SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "validate_existing_data.py"
SPEC = importlib.util.spec_from_file_location("validate_existing_data", SCRIPT)
audit_module = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(audit_module)


class StrictArchiveAuditTests(unittest.TestCase):
    def write_csv(self, path, timestamps, prices):
        path.parent.mkdir(parents=True, exist_ok=True)
        rows = ["timestamp,open,high,low,close,volume"]
        for ts, price in zip(timestamps, prices):
            rows.append(f"{ts},{price},{price + 0.2},{price - 0.2},{price + 0.1},1")
        path.write_text("\n".join(rows) + "\n", encoding="utf-8")

    def test_exact_bid_ask_timestamp_alignment_passes(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            ms = [1735689600000, 1735689660000]
            self.write_csv(root / "bid" / "bid.csv", ms, [2600, 2601])
            self.write_csv(root / "ask" / "ask.csv", ms, [2600.2, 2601.2])
            with patch.object(audit_module, "RAW", root):
                report = audit_module.audit(date(2025, 1, 1), date(2025, 2, 1))
            self.assertEqual(report["bid_ask_alignment"]["bid_only_timestamps"], 0)
            self.assertEqual(report["bid_ask_alignment"]["ask_only_timestamps"], 0)
            self.assertEqual(audit_module.certification_errors(report, ("bid", "ask")), [])
            for side in ("bid", "ask"):
                self.assertEqual(len(report["sides"][side]["files"][0]["sha256"]), 64)
                self.assertEqual(report["sides"][side]["monthly_coverage"]["2025-01"]["rows"], 2)

    def test_material_bid_ask_timestamp_mismatch_blocks_certification(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.write_csv(root / "bid" / "bid.csv",
                           [1735689600000, 1735689660000], [2600, 2601])
            self.write_csv(root / "ask" / "ask.csv",
                           [1735689600000, 1735689720000], [2600.2, 2601.2])
            with patch.object(audit_module, "RAW", root):
                report = audit_module.audit(sides=("bid", "ask"))
            blockers = audit_module.certification_errors(report, ("bid", "ask"))
            self.assertTrue(any("overlap is below 99.99%" in x for x in blockers))

    def test_negligible_single_timestamp_asymmetry_is_reported_but_allowed(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            ms = [1735689600000 + i * 60_000 for i in range(10_000)]
            self.write_csv(root / "bid" / "bid.csv", ms, [2600 + i / 1000 for i in range(len(ms))])
            ask_ms = ms[:5000] + ms[5001:]
            self.write_csv(root / "ask" / "ask.csv", ask_ms, [2600.2 + i / 1000 for i in range(len(ask_ms))])
            with patch.object(audit_module, "RAW", root):
                report = audit_module.audit(sides=("bid", "ask"))
            self.assertEqual(report["bid_ask_alignment"]["bid_only_timestamps"], 1)
            self.assertGreaterEqual(report["bid_ask_alignment"]["timestamp_match_ratio"], 0.9999)
            blockers = audit_module.certification_errors(report, ("bid", "ask"))
            self.assertFalse(any("overlap is below 99.99%" in x for x in blockers))

    def test_missing_requested_month_blocks_certification(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.write_csv(root / "bid" / "bid.csv",
                           [1735689600000], [2600])
            with patch.object(audit_module, "RAW", root):
                report = audit_module.audit(date(2025, 1, 1), date(2025, 3, 1), ("bid",))
            blockers = audit_module.certification_errors(report, ("bid",))
            self.assertTrue(any("requested months without any rows" in x for x in blockers))

    def test_nonflat_out_of_session_source_bars_block_research_certification(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            outside = int(pd.Timestamp("2025-01-04T12:00:00Z").timestamp() * 1000)
            for side, price in (("bid", 2600), ("ask", 2600.2)):
                self.write_csv(root / side / f"{side}.csv",
                               [1735689600000, outside], [price, price + 1])
            with patch.object(audit_module, "RAW", root):
                report = audit_module.audit(sides=("bid", "ask"))
            for side in ("bid", "ask"):
                self.assertEqual(
                    report["sides"][side]["out_of_session_nonflat_or_nonzero_volume_rows"], 1
                )
            blockers = audit_module.certification_errors(report, ("bid", "ask"))
            self.assertTrue(any("outside documented XAUUSD sessions" in x for x in blockers))

    def test_invalid_ohlc_geometry_blocks_certification(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            path = root / "bid" / "bad.csv"
            path.parent.mkdir(parents=True)
            path.write_text(
                "timestamp,open,high,low,close\n1735689600000,2600,2590,2595,2601\n",
                encoding="utf-8")
            with patch.object(audit_module, "RAW", root):
                report = audit_module.audit(sides=("bid",))
            blockers = audit_module.certification_errors(report, ("bid",))
            self.assertTrue(any("invalid OHLC geometry" in x for x in blockers))


if __name__ == "__main__":
    unittest.main()
