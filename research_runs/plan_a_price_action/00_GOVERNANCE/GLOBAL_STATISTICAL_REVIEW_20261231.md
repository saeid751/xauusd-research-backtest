# Global Plan A price-action statistical review — 2026-12-31

## Verdict

**117 registered family/target hypotheses; zero survive DEV-only Holm correction. No strategy is approved.** The two Romano–Wolf survivors are both YTC trend-pullback candidates, but their VAL performance is weak and turns negative after even 0.05R per-trade cost stress.

## Immutable inputs and evidence

- Workflow: https://github.com/saeid751/xauusd-research-backtest/actions/runs/52838093337
- Conclusion: success.
- Code/run revision: 3394f2d2aad8b48f1be3bead053fa2b5d8aa294b.
- Artifact ID: 18276522745.
- Artifact SHA-256: 2bb32cebfe201a713bc6d750f32e29bc8e637df91193a40e4300dc419fc61acc.
- 23-family PA portfolio: workflow 52797519367.
- Corrected Brooks EXP0002: workflow 52789728332.
- M10 VPA EXP0001: workflow 52835530868 (deterministic rerun matched 4,228 trades and metrics from workflow 52835465342).
- M11 TPO EXP0001: workflow 52836926114.
- 117 registered hypotheses: 90 original PA/Brooks + 15 M10 + 12 M11. M10 and M11 are adjacent methods, included in the family-wise search correction.
- 2025+ lockbox excluded.

## DEV-only family-wise inference

- Total family/target hypotheses: 117.
- Simple screen flags (DEV n>=300, mean R>0, PF>1): 42.
- One-sided moving-block bootstrap: 2,000 resamples, 5-business-day blocks, seed 20261230.
- Holm-adjusted p<0.05: **0/117**.
- 3 M10 high-volume-absorption target variants had zero executed trades. They remain in the 117 registered test count; the active return matrix contains 114 candidates.

## Romano–Wolf, DSR and PBO

- Active return-matrix candidates: 114.
- DSR trial count: **117**, explicitly including the three zero-trade registered hypotheses.
- Romano–Wolf stepdown p<0.05: two YTC trend-pullback variants:
  - 3R: DEV n=3,186, mean +0.136R, stepdown p=0.0015.
  - 2R: DEV n=3,219, mean +0.093R, stepdown p=0.0105.
- DSR:
  - YTC 3R: 0.9675.
  - YTC 2R: 0.8818.
  These are approximate daily-R statistics, not broker-net Sharpe ratios.
- CSCV PBO: 0.3294 over 252 valid 5-of-10 block combinations.

## Critical VAL and cost-stress check

| YTC candidate | VAL n | VAL gross mean R | VAL PF | Net mean at 0.05R | Net mean at 0.10R |
|---|---:|---:|---:|---:|---:|
| Trend pullback 1R | 945 | -0.003 | 0.994 | -0.053 | -0.103 |
| Trend pullback 2R | 927 | +0.016 | 1.024 | -0.034 | -0.084 |
| Trend pullback 3R | 916 | +0.035 | 1.047 | -0.015 | -0.065 |

Therefore the Romano–Wolf survivors do not pass the pre-registered VAL cost-stress gate. Positive DEV inference does not establish tradable profitability.

## Rolling-origin selection

- Five DEV-only rolling-origin folds.
- A candidate was selected in 5/5 folds.
- Selected candidate was positive in 3/5 next-year tests and positive after 0.05R stress in 3/5.
- Selected families: Wyckoff spring/upthrust proxy (2 folds) and double-top/bottom (3 folds).
- This is a limited family/target selection stability check, not full bar-level nested parameter walk-forward.

## M10 and M11 contribution

- M10 VPA: 15 family/target hypotheses, 4,228 trades, 0 Holm-significant. Tick volume is broker quote activity, not consolidated traded volume.
- M11 TPO: 12 family/target hypotheses, 2,851 trades, 0 Holm-significant. TPO is an M1 OHLC-range approximation, not volume profile.
- Neither adjacent method produced a statistically approved setup.

## Remaining validation gates

- Broker-native LiteFinance Ask-side validation and calibrated spread/commission/slippage/swap/latency.
- Scheduled-news exclusions and source calendar audit.
- Full parameter-level nested walk-forward and stability/ablation.
- Lockbox 2025+ remains untouched and must be used only after all selection and code freezes.
- External Dukascopy tick research for Volman remains separate from LiteFinance-native conclusions.

## Final conclusion

No XAUUSD setup from the 117 tested family/target hypotheses is approved as profitable. The YTC 2R/3R results are interesting DEV discoveries but fail VAL cost stress. Further work must focus on data/execution fidelity and genuinely independent new hypotheses, not relaxing thresholds or rebranding weak holdout results.
