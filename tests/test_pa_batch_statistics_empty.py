import tempfile
import unittest
from pathlib import Path
import pandas as pd
from scripts.path_a.analyze_pa_batch_statistics import read_trade_csv, run

class EmptyTradeStatisticsTests(unittest.TestCase):
    def test_zero_byte_trade_export_is_valid_empty_result(self):
        with tempfile.TemporaryDirectory() as td:
            p=Path(td)/"trades.csv";p.write_bytes(b"")
            frame=read_trade_csv(p)
            self.assertTrue(frame.empty)
            self.assertIn("family",frame.columns)
            self.assertIn("pnl_r",frame.columns)

    def test_zero_trade_experiment_still_writes_three_target_review(self):
        with tempfile.TemporaryDirectory() as td:
            root=Path(td); trades=root/"trades.csv";trades.write_bytes(b"")
            metrics=root/"metrics.csv"
            pd.DataFrame([
                {"family":"naked_belt","target_r":r,"split":s,"trades":0,"mean_r":None,"profit_factor":None,"max_drawdown_r":0}
                for s in ("DEV","VAL") for r in (1.0,2.0,3.0)
            ]).to_csv(metrics,index=False)
            result=run(trades,metrics,root/"out",reps=50,block=5)
            self.assertEqual(result["tests"],3)
            self.assertEqual(result["dev_flags"],0)
            self.assertEqual(result["holm_significant"],0)
            review=(root/"out"/"STATISTICAL_REVIEW.md").read_text()
            self.assertIn("Candidate family/target tests: 3",review)

if __name__=="__main__":unittest.main()
