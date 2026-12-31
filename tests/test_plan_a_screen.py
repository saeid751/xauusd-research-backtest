import unittest
import numpy as np
import pandas as pd
from scripts.path_a.run_independent_hypothesis_screen import build_signals, resample, event_metrics, session_bucket_mask
from scripts.path_a.run_price_action_portfolio_screen import validate_trades
from scripts.path_a.analyze_pa_batch_statistics import holm_adjust, block_bootstrap_mean, spread_cost_r_per_trade, analyze
from scripts.path_a.run_nested_pa_walkforward import summarize as summarize_nested
from scripts.path_a.run_pa_robustness_diagnostics import cscv_pbo, romano_wolf_stepdown

class PlanATests(unittest.TestCase):
    def test_resample_does_not_fill_empty_intervals(self):
        idx=pd.to_datetime(["2024-01-01T00:00:00Z","2024-01-01T00:02:00Z"])
        x=pd.DataFrame({"open":[1.,2.],"high":[1.2,2.2],"low":[.8,1.8],"close":[1.1,2.1]},index=idx)
        y=resample(x,"1min")
        self.assertEqual(len(y),2)
        self.assertNotIn(pd.Timestamp("2024-01-01T00:01:00Z"),y.index)

    def test_resample_drops_partial_higher_timeframe_candles(self):
        idx=pd.to_datetime(["2024-01-01T00:00:00Z","2024-01-01T00:01:00Z",
                            "2024-01-01T00:02:00Z","2024-01-01T00:04:00Z",
                            "2024-01-01T00:05:00Z","2024-01-01T00:06:00Z",
                            "2024-01-01T00:07:00Z","2024-01-01T00:08:00Z",
                            "2024-01-01T00:09:00Z"])
        x=pd.DataFrame({"open":[1.]*9,"high":[2.]*9,"low":[.5]*9,"close":[1.5]*9},index=idx)
        y=resample(x,"5min")
        self.assertEqual(len(y),1)
        self.assertEqual(y.index[0],pd.Timestamp("2024-01-01T00:05:00Z"))

    def test_strat_312_sequence_is_classified_causally(self):
        idx=pd.date_range("2024-01-01",periods=4,freq="5min",tz="UTC")
        d=pd.DataFrame({
            "open":[7.0,6.0,7.0,9.0],
            "high":[10.0,11.0,10.5,11.0],
            "low":[5.0,4.0,4.5,5.0],
            "close":[8.0,10.0,8.0,10.8]
        },index=idx)
        signals=build_signals(d)
        self.assertEqual(int(signals["strat_312"].iloc[3]),1)

    def test_strat_212_continuation_sequence_is_classified(self):
        idx=pd.date_range("2024-01-01",periods=4,freq="5min",tz="UTC")
        d=pd.DataFrame({
            "open":[7.0,8.0,8.0,9.0],
            "high":[10.0,11.0,10.5,11.0],
            "low":[5.0,6.0,6.5,7.0],
            "close":[8.0,10.5,9.0,10.8]
        },index=idx)
        signals=build_signals(d)
        self.assertEqual(int(signals["strat_212_continuation"].iloc[3]),1)

    def test_nested_walkforward_summary_calculates_risk_metrics(self):
        d=pd.DataFrame({
            "entry_time_utc":["2016-01-01T08:00:00Z","2016-01-02T08:00:00Z","2016-01-03T08:00:00Z"],
            "pnl_r":[1.0,-1.0,2.0]
        })
        s=summarize_nested(d)
        self.assertEqual(s["trades"],3)
        self.assertAlmostEqual(s["mean_r"],2/3)
        self.assertAlmostEqual(s["profit_factor"],3.0)
        self.assertAlmostEqual(s["max_drawdown_r"],-1.0)

    def test_cscv_pbo_handles_full_candidate_index_and_all_combinations(self):
        candidates=[("candidate_a",1.0),("candidate_b",1.0)]
        r=np.vstack([np.ones(10),-np.ones(10)])
        n=np.ones((2,10))
        detail,pbo=cscv_pbo(candidates,r,n,blocks=10,min_is_trades=1,min_oos_trades=1)
        self.assertEqual(len(detail),252)
        self.assertAlmostEqual(pbo,0.0)
        self.assertTrue((detail.selected_family=="candidate_a").all())

    def test_romano_wolf_stepdown_returns_bounded_adjusted_pvalues(self):
        candidates=[("candidate_a",1.0),("candidate_b",1.0)]
        r=np.vstack([np.ones(30),-np.ones(30)])
        n=np.ones((2,30))
        out=romano_wolf_stepdown(candidates,r,n,reps=40,block=3)
        self.assertEqual(len(out),2)
        self.assertTrue(out.romano_wolf_stepdown_p.between(0,1).all())

    def test_spread_snapshot_cost_converts_to_R_per_trade(self):
        d=pd.DataFrame({"risk_price":[2.0,1.0]})
        costs=spread_cost_r_per_trade(d,26.0,1.0,100.0)
        np.testing.assert_allclose(costs,np.array([0.13,0.26]))

    def test_spread_snapshot_cost_adjusts_net_holm_inference(self):
        from scripts.path_a.analyze_pa_batch_statistics import analyze
        days=pd.date_range("2016-01-04",periods=300,freq="B")
        dev=pd.DataFrame({
            "family":["test_family"]*300,"target_r":[1.0]*300,"split":["DEV"]*300,
            "new_york_day":days.strftime("%Y-%m-%d"),"pnl_r":[0.50]*300,"risk_price":[1.0]*300,
        })
        val=pd.DataFrame({
            "family":["test_family"]*2,"target_r":[1.0]*2,"split":["VAL"]*2,
            "new_york_day":["2023-01-03","2023-01-04"],"pnl_r":[0.50]*2,"risk_price":[1.0]*2,
        })
        trades=pd.concat([dev,val],ignore_index=True)
        metrics=pd.DataFrame([
            {"family":"test_family","target_r":1.0,"split":"DEV","trades":300,"mean_r":0.50,"profit_factor":2.0,"max_drawdown_r":0.0},
            {"family":"test_family","target_r":1.0,"split":"VAL","trades":2,"mean_r":0.50,"profit_factor":2.0,"max_drawdown_r":0.0},
        ])
        result=analyze(trades,metrics,reps=40,block=5,spread_points=26.0,
                       point_value_usd_per_lot=1.0,contract_size_oz=100.0).iloc[0]
        self.assertAlmostEqual(result["dev_spread_snapshot_mean_net_R"],0.24,places=9)
        self.assertAlmostEqual(result["val_spread_snapshot_mean_net_R"],0.24,places=9)
        self.assertTrue(result["dev_spread_snapshot_holm_significant"])

    def test_holm_adjustment_is_monotone_and_bounded(self):
        import numpy as np
        adjusted=holm_adjust(np.array([0.01,0.04,0.03]))
        np.testing.assert_allclose(adjusted,np.array([0.03,0.06,0.06]))
        self.assertTrue(((adjusted>=0)&(adjusted<=1)).all())

    def test_block_bootstrap_is_deterministic_and_returns_interval(self):
        daily_r=np.array([1.0,-1.0,2.0,0.0,-1.0,1.0])
        daily_n=np.array([1.0,1.0,1.0,0.0,1.0,1.0])
        a=block_bootstrap_mean(daily_r,daily_n,reps=200,block=2,seed=7)
        b=block_bootstrap_mean(daily_r,daily_n,reps=200,block=2,seed=7)
        self.assertEqual(a,b)
        self.assertLessEqual(a["ci95_low"],a["ci95_high"])
        self.assertGreaterEqual(a["p_one_sided"],0.0)
        self.assertLessEqual(a["p_one_sided"],1.0)

    def test_portfolio_runner_cli_imports_from_repository_root(self):
        import subprocess, sys
        from pathlib import Path
        script=Path(__file__).resolve().parents[1]/"scripts/path_a/run_price_action_portfolio_screen.py"
        result=subprocess.run([sys.executable,str(script),"--help"],capture_output=True,text=True)
        self.assertEqual(result.returncode,0,result.stderr)
        self.assertIn("--source",result.stdout)

    def test_portfolio_trade_audit_accepts_valid_trade_and_rejects_bad_stop(self):
        valid=pd.DataFrame([{
            "split":"VAL","family":"test","target_r":1.0,
            "signal_time_utc":"2024-01-15T07:55:00Z",
            "entry_time_utc":"2024-01-15T08:00:00Z",
            "exit_time_utc":"2024-01-15T08:10:00Z",
            "risk_price":1.0,"atr_m5":1.0,"pnl_r":-1.0
        }])
        self.assertEqual(validate_trades(valid)["violations"],[])
        invalid=valid.copy()
        invalid["risk_price"]=3.0
        self.assertIn("STOP_ATR_RANGE",validate_trades(invalid)["violations"])

    def test_signal_values_are_directional_and_unique(self):
        idx=pd.date_range("2024-01-01",periods=100,freq="min",tz="UTC")
        c=pd.Series(range(100),index=idx,dtype=float)
        d=pd.DataFrame({"open":c-.1,"high":c+.2,"low":c-.2,"close":c})
        s=build_signals(d)
        self.assertNotIn("momentum_breakout", s)
        self.assertTrue(set(s["market_structure_break"].unique()).issubset({-1,0,1}))
        self.assertTrue(set(s["liquidity_sweep_reversal"].unique()).issubset({-1,0,1}))


    def test_engulfing_and_inside_bar_are_causal_directional_families(self):
        idx=pd.date_range("2024-01-01",periods=60,freq="min",tz="UTC")
        o=[100.]*60; c=[100.]*60; h=[101.]*60; l=[99.]*60
        # Bear candle followed by bullish body engulf.
        o[30],c[30],h[30],l[30]=101.,99.5,101.2,99.2
        o[31],c[31],h[31],l[31]=99.0,102.0,102.2,98.8
        # Mother bar, inside bar, then close breakout.
        h[40],l[40]=103.,98.
        h[41],l[41]=102.,99.
        o[42],c[42],h[42],l[42]=101.,104.,104.2,100.8
        d=pd.DataFrame({"open":o,"high":h,"low":l,"close":c},index=idx)
        s=build_signals(d)
        self.assertIn("engulfing_reversal",s)
        self.assertIn("inside_bar_breakout",s)
        self.assertEqual(int(s["engulfing_reversal"].iloc[31]),1)
        self.assertEqual(int(s["inside_bar_breakout"].iloc[42]),1)

    def test_expanded_price_action_method_catalog_is_directional_and_causal(self):
        import numpy as np
        idx=pd.date_range("2024-01-01",periods=180,freq="min",tz="UTC")
        base=100+0.03*np.arange(180)+2.0*np.sin(np.arange(180)/7)
        d=pd.DataFrame({"open":base-0.1,"high":base+0.5,"low":base-0.5,"close":base},index=idx)
        signals=build_signals(d)
        expected={"nial_fuller_pin_bar","nial_fuller_fakey","wyckoff_spring_upthrust_proxy",
                  "ytc_trend_pullback","mack_second_entry_proxy","support_resistance_break_retest",
                  "ict_displacement_fvg","smc_choch_proxy","volman_first_break_m1_proxy",
                  "volman_tipping_point_m1_proxy","strat_212_continuation","strat_212_reversal",
                  "strat_312","strat_122_revstrat"}
        self.assertTrue(expected.issubset(signals))
        for name, series in signals.items():
            self.assertEqual(len(series),len(d),name)
            self.assertTrue(set(series.unique()).issubset({-1,0,1}),name)
        changed=d.copy()
        changed.loc[idx[120]:,"high"]+=1000
        changed.loc[idx[120]:,"low"]-=1000
        changed.loc[idx[120]:,"close"]+=500
        changed_signals=build_signals(changed)
        for name in signals:
            pd.testing.assert_series_equal(signals[name].iloc[:120],changed_signals[name].iloc[:120],check_names=False)

    def test_order_block_retest_uses_prior_opposite_candle_and_later_retest(self):
        idx=pd.date_range("2024-01-01",periods=50,freq="min",tz="UTC")
        o=[100.2]*50; c=[100.]*50; h=[101.]*50; l=[99.]*50
        # Last bearish candle before a bullish displacement through the prior 20-bar high.
        o[24],c[24],h[24],l[24]=100.5,100.0,101.0,99.0
        o[25],c[25],h[25],l[25]=100.5,106.0,106.2,100.4
        # Later revisit of the OB zone, then close back above its high.
        o[26],c[26],h[26],l[26]=100.5,101.5,101.8,100.5
        d=pd.DataFrame({"open":o,"high":h,"low":l,"close":c},index=idx)
        s=build_signals(d)
        self.assertIn("order_block_retest",s)
        self.assertEqual(int(s["order_block_retest"].iloc[25]),0)
        self.assertEqual(int(s["order_block_retest"].iloc[26]),1)


    def test_session_windows_use_dst_aware_new_york_local_time(self):
        # Winter: 07:00 UTC = 02:00 EST; summer: 11:00 UTC = 07:00 EDT.
        times=pd.Series(pd.to_datetime([
            "2024-01-15T07:00:00Z","2024-01-15T12:00:00Z",
            "2024-07-15T11:00:00Z","2024-07-15T16:00:00Z",
            "2024-07-15T14:00:00Z"],utc=True))
        self.assertEqual(session_bucket_mask(times,"LONDON").tolist(),[True,False,False,False,False])
        self.assertEqual(session_bucket_mask(times,"NY_AM").tolist(),[False,True,True,False,False])
        self.assertEqual(session_bucket_mask(times,"OTHER").tolist(),[False,False,False,True,True])


    def test_event_metrics_assigns_session_from_entry_timestamp(self):
        london_idx=pd.date_range("2024-01-15T06:55:00Z",periods=30,freq="min")
        d=pd.DataFrame({"open":[100.]*30,"high":[101.]*30,"low":[99.]*30,"close":[100.]*30},index=london_idx)
        sig=pd.Series(0,index=london_idx); sig.iloc[4]=1  # Entry at 07:00 UTC = 02:00 EST.
        self.assertEqual(event_metrics(d,sig,"VAL","M1","test","LONDON")[0]["events"],1)
        self.assertEqual(event_metrics(d,sig,"VAL","M1","test","OTHER")[0]["events"],0)
        ny_idx=pd.date_range("2024-01-15T11:55:00Z",periods=30,freq="min")
        nd=pd.DataFrame({"open":[100.]*30,"high":[101.]*30,"low":[99.]*30,"close":[100.]*30},index=ny_idx)
        ns=pd.Series(0,index=ny_idx); ns.iloc[4]=1  # Entry at 12:00 UTC = 07:00 EST.
        self.assertEqual(event_metrics(nd,ns,"VAL","M1","test","NY_AM")[0]["events"],1)

    def test_event_entry_is_next_bar_open_and_split_bounded(self):
        idx=pd.date_range("2023-01-01",periods=40,freq="min",tz="UTC")
        d=pd.DataFrame({"open":[100.]*40,"high":[101.]*40,"low":[99.]*40,"close":[100.]*40},index=idx)
        sig=pd.Series(0,index=idx); sig.iloc[2]=1
        rows=event_metrics(d,sig,"VAL","M1","test")
        self.assertEqual(rows[0]["events"],1)
        self.assertEqual(rows[0]["mean_signed_return"],0.0)


    def test_event_cannot_exit_outside_its_split(self):
        idx=pd.date_range("2022-12-31T23:40:00Z",periods=40,freq="min")
        vals=[100.+i for i in range(40)]
        d=pd.DataFrame({"open":vals,"high":[v+1 for v in vals],"low":[v-1 for v in vals],"close":vals},index=idx)
        sig=pd.Series(0,index=idx); sig.iloc[18]=1
        rows=event_metrics(d,sig,"DEV","M1","boundary")
        # Signal is in DEV, but its five-bar exit lands in 2023 (VAL), so it is excluded.
        self.assertEqual(rows[0]["events"],0)

    def test_horizon_exit_is_exactly_h_bars_after_entry(self):
        idx=pd.date_range("2023-01-01",periods=20,freq="min",tz="UTC")
        vals=[100.+i for i in range(20)]
        d=pd.DataFrame({"open":vals,"high":[v+1 for v in vals],"low":[v-1 for v in vals],"close":vals},index=idx)
        sig=pd.Series(0,index=idx); sig.iloc[2]=1
        row=event_metrics(d,sig,"VAL","M1","test")[0]
        self.assertAlmostEqual(row["mean_signed_return"],(107.-103.)/103.)


    def test_nested_pa_walkforward_report_uses_mean_r_wfe_proxy(self):
        from tempfile import TemporaryDirectory
        from pathlib import Path
        from scripts.path_a.run_nested_pa_walkforward import run
        rows=[]
        for year in range(2016,2023):
            rows.append({
                "split":"DEV", "family":"test_candidate", "target_r":2.0,
                "new_york_day":f"{year}-06-01",
                "entry_time_utc":f"{year}-06-01T08:00:00Z", "pnl_r":1.0
            })
        with TemporaryDirectory() as tmp:
            root=Path(tmp)
            source=root/"trades.csv"
            pd.DataFrame(rows).to_csv(source,index=False)
            out=root/"out"
            result=run([source],out,min_train_trades=1)
            report=(out/"NESTED_WALKFORWARD_REVIEW.md").read_text(encoding="utf-8")
            self.assertEqual(result["folds"],5)
            self.assertEqual(result["selected_folds"],5)
            self.assertIn("Mean-R WFE proxy",report)
            self.assertIn("not a full equity-curve walk-forward efficiency measure",report)


    def test_strat_212_reversal_sequence_is_directional(self):
        idx=pd.date_range("2024-01-01",periods=4,freq="5min",tz="UTC")
        d=pd.DataFrame({
            "open":[8.0,8.0,8.0,8.0],
            "high":[10.0,9.5,9.0,9.2],
            "low":[5.0,4.5,5.0,5.1],
            "close":[8.0,8.2,8.1,9.0]
        },index=idx)
        signals=build_signals(d)
        self.assertEqual(int(signals["strat_212_reversal"].iloc[3]),1)

    def test_strat_122_revstrat_detects_failed_break_in_both_directions(self):
        idx=pd.date_range("2024-01-01",periods=4,freq="5min",tz="UTC")
        bullish=pd.DataFrame({
            "open":[8.0,8.0,8.0,8.0],
            "high":[10.0,9.5,9.0,9.2],
            "low":[5.0,5.5,5.0,5.1],
            "close":[8.0,8.2,8.1,9.0]
        },index=idx)
        bearish=pd.DataFrame({
            "open":[8.0,8.0,8.0,8.0],
            "high":[10.0,9.5,10.0,9.8],
            "low":[5.0,5.5,5.6,5.4],
            "close":[8.0,8.2,9.8,8.0]
        },index=idx)
        self.assertEqual(int(build_signals(bullish)["strat_122_revstrat"].iloc[3]),1)
        self.assertEqual(int(build_signals(bearish)["strat_122_revstrat"].iloc[3]),-1)

if __name__=="__main__": unittest.main()
