import unittest
from scripts.crypto.binance_spot_rest_anomaly_crosscheck import compare_rows

class RestCrosscheckTests(unittest.TestCase):
    def setUp(self):
        self.api=[["1512367200000","100","102","99","101","5","1512367259999","500","10","2","200","0"]]
    def test_exact_timestamp_match(self):
        raw=["1512367200000","100","102","99","101","5","1512367259999","500","10","2","200","0"]
        out=compare_rows([raw],self.api)
        self.assertEqual(out["exact_match_count"],1)
        self.assertEqual(out["unresolved_count"],0)
    def test_floor_match_for_offset_timestamp(self):
        raw=["1512367220799","100","102","99","101","5","1512367280798","500","10","2","200","0"]
        out=compare_rows([raw],self.api)
        self.assertEqual(out["floor_match_count"],1)
        self.assertEqual(out["unresolved_count"],0)
    def test_mismatched_values_remain_unresolved(self):
        raw=["1512367220799","100","103","99","101","5","1512367280798","500","10","2","200","0"]
        out=compare_rows([raw],self.api)
        self.assertEqual(out["unresolved_count"],1)
if __name__=="__main__": unittest.main()
