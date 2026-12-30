# Plan A — 17-Family Price-Action Portfolio Screen

## Run identity
- Workflow: https://github.com/saeid751/xauusd-research-backtest/actions/runs/52792153488 — success.
- Artifact ID: 18258882884; artifact SHA-256: 48993d517ab0cf0b21cc1f6f07fb40903a3bd2e33a2460378cbf30ea28447b7f.
- Code revision: 25eb0b88626235238509a615c965971a28d74b8b.
- Pinned LiteFinance XAUUSD_l archive SHA-256 verified by workflow: adc3c7d8472d7042019e5369db3e1696d3ba2bdd16ee04fbb5d0ae473a84ddb5.

## Coverage and execution
- 108 monthly M1 files, 3,211,071 unique rows, 11 identical cross-month duplicate rows removed, zero conflicting duplicate groups.
- 640,570 complete M5 bars; 1,054,813 eligible signals with confirmed M5 swing invalidation across 17 families.
- 123,990 trades across 102 family/target/split metrics: DEV 96,175; VAL 27,815. DEV=2016–2022; VAL=2023–2024; 2025+ lockbox untouched.
- M5 signal, next-observed M1 entry, last confirmed M5 swing stop; reject stop distance outside 0.5–2.0 ATR; 1R/2R/3R targets; 0.5% risk; one position per candidate; max two entries/day; -2R daily stop; London 02–05 and NY AM 07–10; 16:00 ET exit; stop-first same-M1 collision.

## Independent trade-list QA
- All 123,990 trade rows passed: entry after signal close; permitted session entries; stop distance within 0.5–2.0 ATR; max two trades/day; minimum daily realized result -2R; zero overlapping positions; exits by 16:00 ET and before split end.

## Selected gross results

| Family | Target | DEV n | DEV mean R | DEV PF | VAL n | VAL mean R | VAL PF |
|---|---:|---:|---:|---:|---:|---:|---:|
| ICT displacement FVG proxy | 3R | 2,033 | +0.060 | 1.082 | 578 | +0.168 | 1.238 |
| ICT displacement FVG proxy | 2R | 2,053 | +0.028 | 1.043 | 591 | +0.157 | 1.256 |
| FVG continuation proxy | 3R | 3,456 | +0.020 | 1.027 | 983 | +0.105 | 1.145 |
| YTC trend-pullback proxy | 3R | 3,186 | +0.136 | 1.190 | 916 | +0.035 | 1.047 |
| Mack second-entry proxy | 3R | 3,488 | +0.092 | 1.126 | 998 | +0.022 | 1.030 |

These are gross, descriptive portfolio-simulation metrics before costs and news exclusions. A strong VAL average does not override DEV-only selection discipline.

## First-pass statistical and cost review
- A separate DEV-only moving-block bootstrap (2,000 resamples, 5-business-day blocks) and Holm correction across 51 family/target hypotheses found three first-pass DEV-significant candidates: YTC proxy 2R, YTC proxy 3R and Mack second-entry proxy 3R.
- Their VAL gross mean R was only +0.016, +0.035 and +0.022 respectively; VAL PF was 1.024, 1.047 and 1.030. All three became negative under a 0.05R-per-trade cost stress.
- ICT displacement-FVG 2R/3R had the strongest VAL descriptive means, but their DEV block-bootstrap intervals included zero and they did not pass Holm correction. Do not select them using VAL.
- Cost stress values are hypothetical R-per-trade deductions, not calibrated broker commissions or slippage.

## Verdict and limitations
COMPLETED_PROVISIONAL_SCREEN — NOT_APPROVED. This is a common execution-contract screen, not exact reproduction of every discretionary school. BID-only zero-spread proxy; no independent Ask verification, commission, slippage, swap, latency or NFP/CPI/FOMC exclusion. No Romano–Wolf stepdown, nested walk-forward, DSR/PBO/WFE or lockbox validation. No method is approved as profitable.
