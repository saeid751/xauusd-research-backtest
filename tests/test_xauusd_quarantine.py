import csv, tempfile, unittest, tarfile
from pathlib import Path
from scripts.package_xauusd_quarantine import build, verify

class QuarantinePackageTests(unittest.TestCase):
    def test_quarantine_is_hash_verified_and_never_research_eligible(self):
        with tempfile.TemporaryDirectory() as td:
            root=Path(td)/"raw"; (root/"bid").mkdir(parents=True); (root/"ask").mkdir()
            header=["timestamp","open","high","low","close","volume"]
            for side in ("bid","ask"):
                p=root/side/f"xauusd-m1-{side}-2017-01-01-2017-02-01.csv"
                with p.open("w",newline="") as f:
                    w=csv.writer(f); w.writerow(header)
                    w.writerow([1483228800000,1150,1151,1149,1150.5,2])
            diag=Path(td)/"diagnostics.json"; diag.write_text('{"status":"QC_FAILED"}')
            out=Path(td)/"quarantine.tar.gz"
            m=build("2017-01",root,diag,out)
            self.assertEqual(m["status"],"QC_FAILED_QUARANTINE")
            self.assertFalse(m["research_eligible"])
            verified=verify(out)
            self.assertEqual(verified["month"],"2017-01")
    def test_rejects_missing_side(self):
        with tempfile.TemporaryDirectory() as td:
            root=Path(td)/"raw"; (root/"bid").mkdir(parents=True)
            p=root/"bid"/"xauusd-m1-bid-2017-01-01-2017-02-01.csv"
            p.write_text("timestamp,open,high,low,close,volume\n1,1,1,1,1,1\n")
            with self.assertRaises(ValueError): build("2017-01",root,None,Path(td)/"x.tar.gz")

if __name__=="__main__": unittest.main()
