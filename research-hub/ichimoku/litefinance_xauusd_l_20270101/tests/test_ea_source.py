from pathlib import Path
import re

ROOT=Path(__file__).resolve().parents[1]
EA=ROOT/"mt5"/"Ichimoku_Confluence_XAUUSD_l.mq5"
SRC=EA.read_text(encoding="utf-8")

def test_ea_safe_defaults_and_scope():
    assert "EnableTrading=false" in SRC
    assert "AllowForwardTrading=false" in SRC
    assert "MQLInfoInteger(MQL_TESTER)" in SRC
    assert "AllowShort=false" in SRC
    assert "UseFamilyA=false" in SRC and "UseFamilyB=false" in SRC
    assert "UseFamilyC=true" in SRC
    assert "PERIOD_M5" in SRC
    assert '"ICH_CNF_LONG"' in SRC and '"ICH_CNF_SHORT"' in SRC
    assert "XAUUSD_l" in SRC
    assert "#include <Trade/Trade.mqh>" not in SRC
    assert "OrderSend(request,result)" in SRC
    assert '_Symbol!="XAUUSD_l"' in SRC
    assert '_Period!=PERIOD_M5' in SRC

def test_ea_has_risk_and_confluence_controls():
    for token in ["RiskPercent=0.50","RewardRisk=3.0","MaxTradesPerDay=2",
                  "DailyLossLimitPercent=1.0","UseEMAFilter=false",
                  "UseRSIFilter=false","UseADXFilter=false"]:
        assert token in SRC

def test_no_market_execution_in_init():
    init=SRC.split("int OnInit()",1)[1].split("void OnDeinit",1)[0]
    assert "trade.Buy" not in init and "trade.Sell" not in init
