import hashlib
import io
import os
import tempfile
import unittest
import zipfile
from datetime import date

import pandas as pd

from scripts.crypto.coinm_kline_validation import COINM_COLUMNS
from scripts.crypto.pilot_binance_m1_daily import download_one

DAY = date(2024, 12, 31)
START_MS = 1735603200000

class FakeResponse:
    def __init__(self, content=b"", text="", headers=None):
        self.content = content
        self.text = text
        self.headers = headers or {}
    def raise_for_status(self):
        return None
    def iter_content(self, chunk_size=131072):
        yield self.content

class FakeSession:
    def __init__(self, payload, digest, filename):
        self.payload = payload
        self.digest = digest
        self.filename = filename
    def get(self, url, timeout=None, stream=False):
        if url.endswith(".CHECKSUM"):
            return FakeResponse(text=f"{self.digest} {self.filename}")
        return FakeResponse(content=self.payload)
    def head(self, url, timeout=None, allow_redirects=True):
        return FakeResponse(headers={"Content-Length": str(len(self.payload))})

class CoinMDownloadIntegrationTests(unittest.TestCase):
    def test_download_one_routes_coinm_through_dedicated_parser(self):
        opens = [START_MS + i * 60_000 for i in range(1440)]
        frame = pd.DataFrame({
            "open_time": opens, "open": [50000.0]*1440, "high": [50100.0]*1440,
            "low": [49900.0]*1440, "close": [50050.0]*1440,
            "volume_contracts": [10.0]*1440,
            "close_time": [x+59999 for x in opens],
            "base_asset_volume": [0.02]*1440, "number_of_trades": [12]*1440,
            "taker_buy_volume_contracts": [6.0]*1440,
            "taker_buy_base_asset_volume": [0.012]*1440, "ignore": [0]*1440,
        }, columns=COINM_COLUMNS)
        csv_bytes = frame.to_csv(index=False, header=False).encode("utf-8")
        zipped = io.BytesIO()
        with zipfile.ZipFile(zipped, "w", zipfile.ZIP_DEFLATED) as zf:
            zf.writestr("BTCUSD_PERP-1m-2024-12-31.csv", csv_bytes)
        payload = zipped.getvalue()
        filename = "BTCUSD_PERP-1m-2024-12-31.zip"
        digest = hashlib.sha256(payload).hexdigest()

        with tempfile.TemporaryDirectory() as td:
            old_cwd = os.getcwd()
            os.chdir(td)
            try:
                result = download_one(
                    FakeSession(payload, digest, filename),
                    "cm_futures", "BTCUSD_PERP", DAY
                )
            finally:
                os.chdir(old_cwd)

        self.assertEqual(result["market"], "cm_futures")
        self.assertEqual(result["row_count"], 1440)
        self.assertEqual(result["missing_minutes"], 0)
        self.assertEqual(result["source_status"], "DOWNLOADED_CHECKSUM_PASS")
        self.assertEqual(result["timestamp_unit"], "ms")
        self.assertIn("volume_contracts", result["volume_semantics"])
        self.assertEqual(result["zip_crc"], "PASS")

if __name__ == "__main__":
    unittest.main()
