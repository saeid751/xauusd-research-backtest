import csv, hashlib, io, json, tempfile, unittest, zipfile
from pathlib import Path
import pandas as pd
from scripts.crypto.monthly_binance_extractor import parse_monthly_zip, COLUMNS

def make_zip(path, market, month="2025-01", header=False, duplicate=False, offset_ms=0, close_delta_override=None, negative_trade=False):
    start=pd.Timestamp(month+"-01",tz="UTC")
    unit="us" if market=="spot" and month>="2025-01" else "ms"
    scale=1_000_000 if unit=="us" else 1_000
    times=[int(start.timestamp()*scale)+offset_ms*(1000 if unit=="us" else 1),int((start+pd.Timedelta(minutes=1)).timestamp()*scale)+offset_ms*(1000 if unit=="us" else 1)]
    if duplicate: times[1]=times[0]
    rows=[]
    for t in times:
        delta=close_delta_override if close_delta_override is not None and not rows else (60*scale-1)
        rows.append([t,"100","102","99","101","5",t+delta,"500",("-1" if negative_trade else "10"),"2","200","0"])
    if market=="um_futures" and header:
        names=["open_time","open","high","low","close","volume","close_time",
               "quote_volume","count","taker_buy_volume","taker_buy_quote_volume","ignore"]
        payload=io.StringIO(); w=csv.writer(payload); w.writerow(names); w.writerows(rows)
    else:
        payload=io.StringIO(); w=csv.writer(payload); w.writerows(rows)
    with zipfile.ZipFile(path,"w",zipfile.ZIP_DEFLATED) as z:
        z.writestr("sample.csv",payload.getvalue().encode())

class MonthlyParserTests(unittest.TestCase):
    def test_spot_2024_uses_milliseconds(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"spot.zip"; make_zip(p,"spot","2024-12")
            out=parse_monthly_zip(p,"spot","BTCUSDT","2024-12")
            self.assertEqual(out["timestamp_unit"],"ms"); self.assertEqual(out["row_count"],2)
    def test_spot_2025_uses_microseconds(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"spot.zip"; make_zip(p,"spot","2025-01")
            out=parse_monthly_zip(p,"spot","BTCUSDT","2025-01")
            self.assertEqual(out["timestamp_unit"],"us"); self.assertEqual(out["row_count"],2)
    def test_um_header_aliases_are_normalized(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"um.zip"; make_zip(p,"um_futures","2025-01",header=True)
            out=parse_monthly_zip(p,"um_futures","BTCUSDT","2025-01")
            self.assertTrue(out["header_present"]); self.assertEqual(out["row_count"],2)
    def test_duplicate_timestamps_fail(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"bad.zip"; make_zip(p,"spot","2025-01",duplicate=True)
            with self.assertRaisesRegex(ValueError,"duplicate"): parse_monthly_zip(p,"spot","BTCUSDT","2025-01")
    def test_historical_off_minute_source_timestamp_is_flagged_not_rewritten(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"offset.zip"; make_zip(p,"spot","2017-09",offset_ms=20799)
            out=parse_monthly_zip(p,"spot","BTCUSDT","2017-09")
            self.assertEqual(out["minute_alignment_violation_count"],2)
            self.assertIn("NON_MINUTE_ALIGNED_SOURCE_TIMESTAMPS",out["source_anomaly_flags"])
            self.assertEqual(out["first_timestamp_utc"],"2017-09-01T00:00:20.799000+00:00")
    def test_historical_close_time_anomaly_is_flagged(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"close.zip"; make_zip(p,"spot","2017-09",close_delta_override=20798)
            out=parse_monthly_zip(p,"spot","BTCUSDT","2017-09")
            self.assertEqual(out["close_time_interval_violation_count"],1)
            self.assertIn("CLOSE_TIME_INTERVAL_MISMATCH",out["source_anomaly_flags"])
    def test_negative_trade_count_fails(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"negative.zip"; make_zip(p,"spot","2025-01",negative_trade=True)
            with self.assertRaisesRegex(ValueError,"Negative trade count"):
                parse_monthly_zip(p,"spot","BTCUSDT","2025-01")
    def test_sha256_mismatch_fails(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"spot.zip"; make_zip(p,"spot","2025-01")
            with self.assertRaisesRegex(ValueError,"SHA-256"): parse_monthly_zip(p,"spot","BTCUSDT","2025-01","0"*64)

if __name__=="__main__": unittest.main()
