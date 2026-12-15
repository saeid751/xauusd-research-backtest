import json
import math
import os
import tempfile
import unittest
from pathlib import Path

import pandas as pd

from scripts import multi_market_infra as m


class TestDiskPreflight(unittest.TestCase):
    def test_headroom_required(self):
        with tempfile.TemporaryDirectory() as tmp:
            stats = m.disk_stats(tmp)
            required = max(1, stats["free_bytes"] // 4)
            ok = m.disk_preflight(tmp, required)
            self.assertTrue(ok["headroom_ok"])
            self.assertEqual(ok["required_with_headroom_bytes"], math.ceil(required * 1.30))

    def test_insufficient_space_fails(self):
        with tempfile.TemporaryDirectory() as tmp:
            stats = m.disk_stats(tmp)
            too_big = stats["free_bytes"] * 2
            decision = m.disk_preflight(tmp, too_big)
            self.assertFalse(decision["ok"])
            self.assertFalse(decision["headroom_ok"])
            self.assertLess(decision["margin_bytes"], 0)

    def test_negative_required_raises(self):
        with self.assertRaises(ValueError):
            m.disk_preflight(".", -1)

    def test_capacity_plan_applies_30_percent(self):
        plan = m.plan_capacity(
            [{"name": "a", "units": 10, "bytes_per_unit": 100}, {"name": "b", "units": 2, "bytes_per_unit": 50}]
        )
        self.assertEqual(plan["total_bytes"], 1100)
        self.assertEqual(plan["safe_required_bytes"], math.ceil(1100 * 1.30))


class TestLayoutAndNoOverwrite(unittest.TestCase):
    def test_layout_separates_layers(self):
        with tempfile.TemporaryDirectory() as tmp:
            paths = m.ensure_layout(tmp)
            self.assertEqual(len(set(paths.values())), len(paths))
            for rel in ("raw/immutable", "raw/validated", "processed", "tmp", "checkpoints"):
                self.assertIn(rel, m.STORAGE_LAYERS.values())
                self.assertTrue((Path(tmp) / rel).is_dir())

    def test_publish_exclusive_skips_verified(self):
        with tempfile.TemporaryDirectory() as tmp:
            src = Path(tmp) / "src.bin"
            src.write_bytes(b"hello")
            dest = Path(tmp) / "raw/immutable/src.bin"
            self.assertEqual(m.publish_exclusive(src, dest), "published")
            self.assertEqual(m.publish_exclusive(src, dest), "skipped_existing_verified")
            self.assertEqual(dest.read_bytes(), b"hello")

    def test_publish_exclusive_conflict_never_overwrites(self):
        with tempfile.TemporaryDirectory() as tmp:
            src = Path(tmp) / "src.bin"
            src.write_bytes(b"new")
            dest = Path(tmp) / "raw/immutable/src.bin"
            dest.parent.mkdir(parents=True)
            dest.write_bytes(b"old")
            with self.assertRaises(m.ConflictError):
                m.publish_exclusive(src, dest)
            self.assertEqual(dest.read_bytes(), b"old")


class TestManifestCheckpointResume(unittest.TestCase):
    def test_manifest_and_verification(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "a.bin").write_bytes(b"abc")
            (root / "b.bin").write_bytes(b"defg")
            manifest = m.build_manifest(
                [m.manifest_entry(root / "a.bin", root=root), m.manifest_entry(root / "b.bin", root=root)]
            )
            result = m.verify_manifest(manifest, root=root)
            self.assertTrue(result["ok"])
            self.assertEqual(result["checked"], 2)
            (root / "b.bin").write_bytes(b"tampered")
            result2 = m.verify_manifest(manifest, root=root)
            self.assertFalse(result2["ok"])
            self.assertEqual(result2["hash_mismatch_count"], 1)

    def test_checkpoint_roundtrip_and_recovery(self):
        with tempfile.TemporaryDirectory() as tmp:
            ck = Path(tmp) / "checkpoints" / "state.json"
            self.assertEqual(m.load_checkpoint(ck)["batches_done"], [])
            state = m.load_checkpoint(ck)
            state["batches_done"].append("BTCUSDT/2026-11")
            m.save_checkpoint(ck, state)
            loaded = m.load_checkpoint(ck)
            self.assertIn("BTCUSDT/2026-11", loaded["batches_done"])
            self.assertIsNotNone(loaded["updated_utc"])
            # atomic replace leaves no temp files
            self.assertEqual([p.name for p in ck.parent.iterdir()], ["state.json"])

    def test_resume_skips_only_healthy(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            good = root / "good.bin"
            good.write_bytes(b"ok")
            bad = root / "bad.bin"
            bad.write_bytes(b"corrupt")
            items = [
                {"id": "good", "path": good, "sha256": m.sha256_bytes(b"ok"), "size": 2},
                {"id": "bad", "path": bad, "sha256": m.sha256_bytes(b"expected"), "size": 8},
                {"id": "missing", "path": root / "missing.bin", "sha256": "x", "size": 1},
            ]
            plan = m.plan_resume(items)
            self.assertEqual(plan["skip"], ["good"])
            self.assertEqual(plan["fetch"], ["bad", "missing"])


class TestTimeframeBoundaries(unittest.TestCase):
    def test_utc_floors(self):
        ts = pd.Timestamp("2026-11-04 13:47:31", tz="UTC")
        self.assertEqual(m.tf_bucket_start(ts, "M5"), pd.Timestamp("2026-11-04 13:45", tz="UTC"))
        self.assertEqual(m.tf_bucket_start(ts, "M15"), pd.Timestamp("2026-11-04 13:45", tz="UTC"))
        self.assertEqual(m.tf_bucket_start(ts, "H4"), pd.Timestamp("2026-11-04 12:00", tz="UTC"))
        self.assertEqual(m.tf_bucket_start(ts, "D1"), pd.Timestamp("2026-11-04 00:00", tz="UTC"))

    def test_week_is_monday_utc(self):
        # 2026-11-01 is a Sunday; its week starts Monday 2026-10-26.
        ts = pd.Timestamp("2026-11-01 23:59", tz="UTC")
        self.assertEqual(m.tf_bucket_start(ts, "W1"), pd.Timestamp("2026-10-26 00:00", tz="UTC"))
        self.assertEqual(
            m.tf_close_time(pd.Timestamp("2026-10-26", tz="UTC"), "W1"),
            pd.Timestamp("2026-11-02 00:00", tz="UTC") - pd.Timedelta(microseconds=1),
        )

    def test_month_boundaries(self):
        ts = pd.Timestamp("2026-11-30 23:59:30", tz="UTC")
        start = m.tf_bucket_start(ts, "MN1")
        self.assertEqual(start, pd.Timestamp("2026-11-01", tz="UTC"))
        self.assertEqual(
            m.tf_close_time(start, "MN1"),
            pd.Timestamp("2026-12-01", tz="UTC") - pd.Timedelta(microseconds=1),
        )

    def test_validate_frame_rejects_misaligned(self):
        ts = pd.Timestamp("2026-11-04 13:47:00", tz="UTC")
        df = pd.DataFrame(
            {
                "open_time": [ts],
                "open": [1.0],
                "high": [2.0],
                "low": [0.5],
                "close": [1.5],
                "volume": [10.0],
            }
        )
        self.assertFalse(m.validate_timeframe_frame(df, "M5")["ok"])
        aligned = df.copy()
        aligned["open_time"] = pd.Timestamp("2026-11-04 13:45:00", tz="UTC")
        self.assertTrue(m.validate_timeframe_frame(aligned, "M5")["ok"])


class TestMarketConfig(unittest.TestCase):
    def test_five_markets_valid(self):
        self.assertEqual(set(m.MARKETS), {"XAUUSD", "CRYPTO", "EURUSD", "DOW_JONES", "NASDAQ"})
        self.assertEqual(m.validate_market_config(), [])

    def test_missing_field_detected(self):
        broken = {"EURUSD": {"market": "fx"}}
        errors = m.validate_market_config(broken)
        self.assertTrue(errors)
        self.assertTrue(any("missing" in e for e in errors))


class TestBinanceParsers(unittest.TestCase):
    def _rows(self, unit="ms", header=False, futures=False):
        base_ms = 1_735_603_200_000  # 2024-12-31T00:00:00Z in milliseconds
        if unit == "ms":
            open_value, step, delta = base_ms, 60_000, 59_999
        else:
            open_value, step, delta = base_ms * 1000, 60_000_000, 59_999_999
        lines = []
        if header and futures:
            lines.append("open_time,open,high,low,close,volume,close_time,quote_volume,count,taker_buy_volume,taker_buy_quote_volume,ignore")
        for i in range(3):
            o = open_value + i * step
            c = o + delta
            lines.append(f"{o},10,12,9,11,5,{c},55,7,2,20,0")
        return ("\n".join(lines) + "\n").encode()

    def test_spot_milliseconds_before_2025(self):
        parsed = m.parse_binance_kline_csv(self._rows("ms"), "spot")
        self.assertEqual(parsed["timestamp_unit"], "ms")
        self.assertEqual(parsed["rows"], 3)
        self.assertEqual(str(parsed["dataframe"]["open_time"].iloc[0]), "2024-12-31 00:00:00+00:00")

    def test_spot_microseconds(self):
        parsed = m.parse_binance_kline_csv(self._rows("us"), "spot")
        self.assertEqual(parsed["timestamp_unit"], "us")

    def test_futures_header_aliases(self):
        parsed = m.parse_binance_kline_csv(self._rows("ms", header=True, futures=True), "um_futures")
        df = parsed["dataframe"]
        self.assertEqual(int(df["trades"].iloc[0]), 7)
        self.assertEqual(float(df["taker_buy_base"].iloc[0]), 2.0)
        self.assertEqual(float(df["taker_buy_quote"].iloc[0]), 20.0)

    def test_coin_m_is_blocked(self):
        with self.assertRaises(NotImplementedError):
            m.parse_binance_kline_csv(self._rows("ms"), "cm_futures")

    def test_bad_close_time_rejected(self):
        bad = self._rows("ms").replace(b"1735603259999", b"1735603259998", 1)
        with self.assertRaises(ValueError):
            m.parse_binance_kline_csv(bad, "spot")

    def test_inf_rejected(self):
        bad = self._rows("ms").replace(b",10,12,9,11,5,", b",inf,12,9,11,5,")
        with self.assertRaises(ValueError):
            m.parse_binance_kline_csv(bad, "spot")

    def test_taker_buy_exceeds_volume_rejected(self):
        bad = self._rows("ms").replace(b",5,", b",5,").replace(b",7,2,20,0", b",7,6,20,0")
        with self.assertRaises(ValueError):
            m.parse_binance_kline_csv(bad, "spot")


if __name__ == "__main__":
    unittest.main()
