from __future__ import annotations

import json
import hashlib
import sys
import tempfile
import unittest
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
QA_SCRIPTS = ROOT / "qa" / "scripts"
if str(QA_SCRIPTS) not in sys.path:
    sys.path.insert(0, str(QA_SCRIPTS))

import backtest_xauusd_flat_range as runner
from market_sessions import session_open_minute_series


def _write_m1(path: Path, index: pd.DatetimeIndex, offset: float = 0.0):
    n = len(index)
    base = 2000.0 + offset
    frame = pd.DataFrame({
        "timestamp": index.asi8 // 1_000_000,
        "open": np.full(n, base),
        "high": np.full(n, base + 0.10),
        "low": np.full(n, base - 0.10),
        "close": np.full(n, base),
        "volume": np.ones(n, dtype="int64"),
    })
    frame.to_csv(path, index=False)


class FlatArchiveBacktestRunnerTests(unittest.TestCase):
    def test_imports_corrected_qa_engine(self):
        self.assertIn("qa", str(runner.make_signals.__code__.co_filename).replace("\\", "/"))

    def test_gap_runs_groups_consecutive_missing_minutes(self):
        idx = pd.DatetimeIndex([
            "2025-01-02T12:00:00Z",
            "2025-01-02T12:01:00Z",
            "2025-01-02T12:04:00Z",
        ])
        runs = runner.gap_runs(idx)
        self.assertEqual(runs, [
            {"start_utc": "2025-01-02T12:00:00+00:00",
             "end_utc": "2025-01-02T12:01:00+00:00", "minutes": 2},
            {"start_utc": "2025-01-02T12:04:00+00:00",
             "end_utc": "2025-01-02T12:04:00+00:00", "minutes": 1},
        ])

    def test_transfer_manifest_verifies_all_566_raw_m1_files_by_sha256(self):
        with tempfile.TemporaryDirectory(prefix="xauusd-transfer-manifest-test-") as tmp:
            root = Path(tmp)
            infos = []
            rows = []
            for i in range(566):
                name = f"XAUUSD_{2003 + i // 12:04d}-{i % 12 + 1:02d}_M1_{'BID' if i % 2 == 0 else 'ASK'}.csv"
                payload = f"raw-file-{i}".encode()
                digest = hashlib.sha256(payload).hexdigest()
                infos.append({"path": str(root / name), "size_bytes": len(payload), "sha256": digest})
                rows.append({"name": name, "size": len(payload), "sha256": digest})
            manifest_path = root / "TRANSFER_MANIFEST.json"
            manifest_path.write_text(json.dumps({"files": rows}), encoding="utf-8")
            result = runner.verify_transfer_manifest(manifest_path, infos)
            self.assertEqual(result["status"], "PASS")
            self.assertEqual(result["verified_raw_m1_file_count"], 566)
            self.assertEqual(result["verified_raw_m1_bytes"], sum(x["size_bytes"] for x in infos))
            infos[0]["sha256"] = "0" * 64
            with self.assertRaisesRegex(ValueError, "SHA-256 mismatch"):
                runner.verify_transfer_manifest(manifest_path, infos)

    def test_github_archive_manifest_verifies_283_months_and_566_raw_files(self):
        with tempfile.TemporaryDirectory(prefix="xauusd-github-manifest-test-") as tmp:
            root = Path(tmp)
            bundles = []
            infos = []
            for i in range(283):
                month = f"{2003 + (4 + i) // 12:04d}-{(4 + i) % 12 + 1:02d}"
                bundle = {"month": month}
                for side in ("bid", "ask"):
                    name = f"XAUUSD_{month}_M1_{side.upper()}.csv"
                    payload = f"{month}-{side}".encode()
                    digest = hashlib.sha256(payload).hexdigest()
                    first = "2003-05-05 00:01:00+00:00"
                    last = "2003-05-30 20:59:00+00:00"
                    bundle.update({f"{side}_file": name, f"{side}_sha256": digest,
                                   f"{side}_size": len(payload), f"{side}_rows": 10,
                                   f"{side}_first": first, f"{side}_last": last})
                    infos.append({"path": str(root / name), "size_bytes": len(payload),
                                  "sha256": digest, "rows": 10, "first_utc": pd.Timestamp(first).isoformat(),
                                  "last_utc": pd.Timestamp(last).isoformat()})
                bundles.append(bundle)
            manifest_path = root / "manifest.json"
            manifest_path.write_text(json.dumps({"total_months": 283, "bundles": bundles}), encoding="utf-8")
            result = runner.verify_github_archive_manifest(manifest_path, infos)
            self.assertEqual(result["status"], "PASS")
            self.assertEqual(result["verified_raw_m1_file_count"], 566)
            infos[0]["sha256"] = "0" * 64
            with self.assertRaisesRegex(ValueError, "GitHub archive SHA-256 mismatch"):
                runner.verify_github_archive_manifest(manifest_path, infos)

    def test_gap_exposure_flags_only_trades_crossing_missing_expected_minutes(self):
        trades = pd.DataFrame({
            "entry_time": [
                "2025-01-06T09:59:00Z",
                "2025-01-06T10:02:00Z",
                "2025-01-06T11:59:00Z",
            ],
            "exit_time": [
                "2025-01-06T10:01:00Z",
                "2025-01-06T11:59:00Z",
                "2025-01-06T12:00:00Z",
            ],
            "r_multiple": [-1.0, 2.0, -0.5],
        })
        missing = pd.DatetimeIndex([
            "2025-01-06T10:00:00Z",
            "2025-01-06T10:01:00Z",
            "2025-01-06T12:00:00Z",
        ])
        out = runner.annotate_gap_exposure(trades, missing)
        self.assertEqual(out["gap_exposed"].tolist(), [True, False, True])
        self.assertEqual(out["gap_exposed_missing_minutes"].tolist(), [2, 0, 1])
        self.assertEqual(int((~out["gap_exposed"]).sum()), 1)

    def test_event_calendar_uses_reference_periods_and_documented_cancellations(self):
        with tempfile.TemporaryDirectory(prefix="xauusd-event-coverage-test-") as tmp:
            root = Path(tmp)
            csv_path = root / "events.csv"
            pd.DataFrame([
                {"event_type": "NFP", "timestamp_utc": "2025-11-20T13:30:00Z", "time_status": "EXPLICIT_BLS_TIME"},
                {"event_type": "CPI", "timestamp_utc": "2025-12-18T13:30:00Z", "time_status": "EXPLICIT_BLS_REVISED_RELEASE_DATE"},
            ]).to_csv(csv_path, index=False)
            meta_path = root / "events.json"
            meta_path.write_text(json.dumps({
                "status": "PASS_WITH_INFERRED_FOMC_TIMES",
                "csv_sha256": hashlib.sha256(csv_path.read_bytes()).hexdigest(),
                "unresolved_fomc_pages": [],
                "bls_month_coverage": {"by_type": {
                    "NFP": {"unexplained_missing_reference_months": [], "duplicate_reference_months": [], "unexpected_reference_months": []},
                    "CPI": {"unexplained_missing_reference_months": [], "duplicate_reference_months": [], "unexpected_reference_months": []},
                }},
            }), encoding="utf-8")
            events, meta = runner.load_event_calendar(csv_path, meta_path, ["2025-10", "2025-11", "2025-12"])
            self.assertEqual(len(events), 2)
            self.assertEqual(meta["status"], "PASS_WITH_INFERRED_FOMC_TIMES")
            self.assertTrue(meta["csv_sha256_verified"])

    def test_event_calendar_rejects_csv_hash_mismatch(self):
        with tempfile.TemporaryDirectory(prefix="xauusd-event-hash-test-") as tmp:
            root = Path(tmp)
            csv_path = root / "events.csv"
            pd.DataFrame([
                {"event_type": "NFP", "timestamp_utc": "2025-11-20T13:30:00Z", "time_status": "EXPLICIT_BLS_TIME"},
                {"event_type": "CPI", "timestamp_utc": "2025-12-18T13:30:00Z", "time_status": "EXPLICIT_BLS_REVISED_RELEASE_DATE"},
            ]).to_csv(csv_path, index=False)
            meta_path = root / "events.json"
            meta_path.write_text(json.dumps({
                "status": "PASS", "csv_sha256": "0" * 64, "unresolved_fomc_pages": [],
                "bls_month_coverage": {"by_type": {
                    "NFP": {"unexplained_missing_reference_months": [], "duplicate_reference_months": [], "unexpected_reference_months": []},
                    "CPI": {"unexplained_missing_reference_months": [], "duplicate_reference_months": [], "unexpected_reference_months": []},
                }},
            }), encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "CSV SHA-256"):
                runner.load_event_calendar(csv_path, meta_path, ["2025-10", "2025-11"])

    def test_event_calendar_rejects_unexplained_reference_period_gap(self):
        with tempfile.TemporaryDirectory(prefix="xauusd-event-gap-test-") as tmp:
            root = Path(tmp)
            csv_path = root / "events.csv"
            pd.DataFrame([{"event_type": "NFP", "timestamp_utc": "2025-11-20T13:30:00Z", "time_status": "EXPLICIT_BLS_TIME"}]).to_csv(csv_path, index=False)
            meta_path = root / "events.json"
            meta_path.write_text(json.dumps({
                "status": "PASS", "unresolved_fomc_pages": [],
                "bls_month_coverage": {"by_type": {
                    "NFP": {"unexplained_missing_reference_months": ["2025-10"], "duplicate_reference_months": [], "unexpected_reference_months": []},
                    "CPI": {"unexplained_missing_reference_months": [], "duplicate_reference_months": [], "unexpected_reference_months": []},
                }},
            }), encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "reference-period coverage invalid"):
                runner.load_event_calendar(csv_path, meta_path, ["2025-10", "2025-11"])

    def test_flat_range_runner_end_to_end_with_certified_event_calendar(self):
        with tempfile.TemporaryDirectory(prefix="xauusd-flat-runner-test-") as tmp:
            tmp_path = Path(tmp)
            data_dir = tmp_path / "raw"
            out_dir = tmp_path / "out"
            data_dir.mkdir()
            start = pd.Timestamp("2025-01-01T00:00:00Z")
            end = pd.Timestamp("2025-02-01T00:00:00Z")
            expected = session_open_minute_series(start, end)
            idx = expected.loc[expected.astype(bool)].index
            self.assertGreater(len(idx), 10_000)

            _write_m1(data_dir / "XAUUSD_2025-01_M1_BID.csv", idx, 0.0)
            _write_m1(data_dir / "XAUUSD_2025-01_M1_ASK.csv", idx, 0.20)

            events = pd.DataFrame([
                {"event_type": "NFP", "timestamp_utc": "2025-01-10T13:30:00Z", "time_status": "EXPLICIT_BLS_TIME"},
                {"event_type": "CPI", "timestamp_utc": "2025-01-15T13:30:00Z", "time_status": "EXPLICIT_BLS_TIME"},
                {"event_type": "FOMC_STATEMENT", "timestamp_utc": "2025-01-29T19:00:00Z", "time_status": "EXPLICIT_MINUTES_RELEASE_TIME"},
            ])
            event_csv = tmp_path / "events.csv"
            events.to_csv(event_csv, index=False)
            event_meta = tmp_path / "events.meta.json"
            event_meta.write_text(json.dumps({
                "status": "PASS",
                "unresolved_fomc_pages": [],
                "counts_by_type": {"NFP": 1, "CPI": 1, "FOMC_STATEMENT": 1},
                "counts_by_time_status": {"EXPLICIT_BLS_TIME": 2, "EXPLICIT_MINUTES_RELEASE_TIME": 1},
            }), encoding="utf-8")

            report = runner.run_range(
                data_dir=data_dir,
                start="2025-01-01T00:00:00Z",
                end_exclusive="2025-02-01T00:00:00Z",
                event_calendar=event_csv,
                event_metadata=event_meta,
                output_dir=out_dir,
                label="test_2025_01",
            )

            self.assertEqual(report["status"], "COMPLETED_R_MULTIPLE_BASELINE")
            self.assertEqual(report["dataset"]["expected_open_m1_coverage"]["missing_expected_open_minutes"], 0)
            self.assertEqual(report["event_calendar"]["status"], "PASS")
            self.assertFalse(report["parameters"]["risk_fraction_applied"])
            self.assertTrue((out_dir / "test_2025_01_corrected_ema_baseline.json").is_file())
            self.assertTrue(report["scenarios"]["zero_spread_all_events_15m"]["base"]["zero_spread"])
            self.assertFalse(report["scenarios"]["source_bid_ask_all_events_15m"]["base"]["zero_spread"])
            self.assertEqual(
                report["execution_spread_assumption"]["primary"],
                "zero_spread_midpoint (user-stated LiteFinance spread assumption)",
            )
            self.assertTrue((out_dir / "test_2025_01_trades_zero_spread_base.csv").is_file())
            self.assertTrue((out_dir / "test_2025_01_trades_zero_spread_slippage_0_10.csv").is_file())
            self.assertTrue((out_dir / "test_2025_01_trades_zero_spread_slippage_0_20.csv").is_file())
            self.assertTrue((out_dir / "test_2025_01_trades_source_bid_ask_base.csv").is_file())


if __name__ == "__main__":
    unittest.main()
