# Global Plan A price-action statistical review — 153 hypotheses — 2026-12-31

## Verdict

**153 registered family/target hypotheses; zero survive the DEV-only Holm gate. No setup is approved.** Two YTC trend-pullback candidates survive Romano–Wolf stepdown, but both fail the VAL cost-stress gate. YTC 3R has DSR 0.9603, yet CSCV PBO 0.3135 exceeds the 0.25 acceptance ceiling and VAL net mean is negative after 0.05R cost.

## Immutable evidence

- Workflow: https://github.com/saeid751/xauusd-research-backtest/actions/runs/52841062468
- Conclusion: success.
- Code/run revision: a2655168b96675a91fdad298825e51b5e0328980.
- Artifact ID: 18278527217.
- Artifact SHA-256: 204b2857bab0aed04f37f628a647ec3c7b5abfe0016f7f613d8b760f6a2c38a0.
- Source: LiteFinance XAUUSD_l M1 archive SHA-256 adc3c7d8472d7042019e5369db3e1696d3ba2bdd16ee04fbb5d0ae473a84ddb5.
- Included experiment families: 23-family PA portfolio, corrected Brooks EXP0002, M10 VPA EXP0001, M11 TPO EXP0001, M14 Joe Ross, M15 Naked Forex (six setups in EXP0001), M16 James16.
- Total registered tests: 90 original PA/Brooks + 15 M10 + 12 M11 + 36 M14–M16 = 153.
- 144 active return-matrix candidates; 9 zero-trade hypotheses remain included in the 153-trial DSR count and Holm family.
- DEV 2016–2022, VAL 2023–2024. 2025+ lockbox not used.

## DEV-only family-wise inference

- 44/153 simple screen flags (DEV n>=300, positive mean R, PF>1).
- 87/153 have at least 300 DEV trades and are eligible for inferential testing.
- Underpowered hypotheses receive p=1 before Holm adjustment.
- One-sided moving-block bootstrap: 2,000 resamples, 5-business-day blocks, seed 20261230.
- Holm-adjusted p<0.05: **0/153**.

## Romano–Wolf, DSR and PBO

- Active return-matrix candidates: 144.
- DSR trial count: **153**, including nine zero-trade hypotheses.
- Romano–Wolf stepdown p<0.05: two candidates:
  - YTC trend pullback 3R: DEV n=3,186, mean +0.136R, stepdown p=0.0010.
  - YTC trend pullback 2R: DEV n=3,219, mean +0.093R, stepdown p=0.0080.
- DSR:
  - YTC 3R: 0.9603 (passes the numerical 0.95 threshold, but not the other gates).
  - YTC 2R: 0.8628.
- CSCV PBO: 0.3135 across 252 valid 5-of-10 block combinations; this fails the PBO<=0.25 gate.

## VAL and cost stress

| YTC candidate | VAL n | VAL gross mean R | VAL PF | Net mean at 0.05R | Net mean at 0.10R |
|---|---:|---:|---:|---:|---:|
| Trend pullback 1R | 945 | -0.003 | 0.994 | -0.053 | -0.103 |
| Trend pullback 2R | 927 | +0.016 | 1.024 | -0.034 | -0.084 |
| Trend pullback 3R | 916 | +0.035 | 1.047 | -0.015 | -0.065 |

Both Romano–Wolf survivors fail the VAL cost-stress gate. No VAL sample was used to select candidates.

## M14–M16 contribution

- Joe Ross: six hypotheses; 1-2-3 breakout 2R/3R are simple DEV flags but neither is Holm-significant; Ross Hook is underpowered.
- Naked Forex EXP0001: 18 hypotheses; none has 300 DEV trades; Big Shadow's initial apparent significance at n=5 was invalidated by the 300-trade eligibility gate. Belt is not included in this 153-test review and remains a separate experiment.
- James16: 12 hypotheses; none has 300 DEV trades; no simple screen flag.
- Corrected M14–M16 inference run: https://github.com/saeid751/xauusd-research-backtest/actions/runs/52840946065. Underpowered hypotheses cannot pass Holm.

## M10 and M11 contribution

- M10 VPA: 15 hypotheses, 4,228 trades, 0 Holm-significant; tick volume is broker quote activity, not consolidated traded volume.
- M11 TPO: 12 hypotheses, 2,851 trades, 0 Holm-significant; M1 OHLC-range TPO approximation, not volume profile.

## Rolling-origin selection

- Five DEV-only rolling-origin folds.
- Candidate selected in 5/5 folds; selected candidate positive in 3/5 next-year tests and after 0.05R stress in 3/5.
- Selected families: Wyckoff spring/upthrust proxy (2 folds) and double-top/bottom (3 folds).
- This is a limited family/target selection stability check, not full bar-level nested parameter walk-forward.

## Remaining validation gates

- Broker-native LiteFinance Ask-side validation and calibrated spread/commission/slippage/swap/latency.
- Scheduled-news exclusions and source calendar audit.
- Full parameter-level nested walk-forward, ablation and stability tests.
- 2025+ lockbox remains untouched and must be used only after all selection and code freezes.
- Volman external Dukascopy 70-tick results remain separate from LiteFinance-native results.

## Final conclusion

No XAUUSD setup from the 153 registered family/target hypotheses is approved as profitable. YTC 3R is the strongest statistical survivor but fails PBO and VAL cost-stress gates. Do not relax thresholds or treat small-sample proxy results as confirmation.
