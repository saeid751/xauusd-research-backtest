# M23 — London / NY Opening Range Breakout (EXP0001)

- Workflow: https://github.com/saeid751/xauusd-research-backtest/actions/runs/52849853114 — success.
- Artifact: `18281491971`; digest SHA-256 `cf55084865e88df01e1a20987e544dedea3b45ca8e9d56ecb86f86135d8e4fab`.
- Source: pinned LiteFinance XAUUSD_l M1 archive SHA-256 `adc3c7d8472d7042019e5369db3e1696d3ba2bdd16ee04fbb5d0ae473a84ddb5`; 108 months, 3,211,071 unique rows after 11 identical copies removed; zero conflicting duplicates.
- 3,058 calendar dates; 4,420 incomplete opening windows excluded (no synthetic bars); 8,296 signals; 24,642 trades across 36 family/target hypotheses; zero trade-QA violations.
- 2025+ lockbox untouched.

## DEV and VAL observations

Best descriptive candidate: **London 60-minute opening-range breakout, 3R**:
- DEV n=985, mean +0.113R, PF 1.158.
- VAL n=141, mean +0.173R, PF 1.246.
- Five rolling-origin folds selected this family/target 5/5. Next-year gross results were positive 3/5 and positive after 0.05R stress 3/5; test sample sizes varied (222, 194, 56, 84, 63).

Other notable descriptive variants:
- NY AM 60-minute ORB 3R: DEV n=576, mean +0.095R, PF 1.138; VAL n=43, mean -0.002R, PF 0.997.
- NY AM 60-minute ORB 2R: DEV n=576, mean +0.071R, PF 1.113; VAL n=43, mean +0.047R, PF 1.071.
- Most failed-break reversal variants had DEV samples below 200 and did not show stable holdout performance. Small VAL leaders (e.g. n=2) are not meaningful evidence.

## Statistical and stability review

- 8/36 DEV variants passed the simple descriptive screen (n>=300, mean R>0, PF>1); **0/36 Holm-significant**.
- Romano–Wolf stepdown survivors: 0.
- Highest approximate DSR: 0.4664 (London 60m ORB 3R), below the 0.95 threshold.
- CSCV PBO: 0.0714 across 252 valid combinations. This low PBO does not override failed inferential gates or small/variable OOS samples.
- Five rolling-origin folds selected London 60m ORB 3R in 5/5; only 3/5 next-year folds were positive after 0.05R stress.
- Verdict: **EXPLORATORY_ONLY / NOT_APPROVED**. London 60m ORB 3R is a follow-up candidate, not an approved profitable setup.

## Execution and scope limitations

- London 02:00 ET and NY AM 07:00 ET are fixed research anchors aligned to the requested sessions, not official centralized gold exchange opens.
- First M1 close beyond frozen range; failed-break reversal requires return inside within five observed M1 bars.
- BID-only zero-spread proxy; no Ask verification, calibrated spread/commission/slippage/swap/latency or scheduled-news exclusions.
- Session strategy family overlaps with generic breakout/failure families and is included in the next global multiple-testing review.
