# XAUUSD Price-Action AI Opinion Re-Audit — 2026-12-31

## Scope and evidence boundary
This is a re-audit of the existing GitHub experiment reports and the user's research mandate. It is not a new backtest and does not claim that every original AI response was independently re-read verbatim. The raw opinion-bank files were not discoverable through the available GitHub file interface in this pass; the completed experiment reports and their recorded hypothesis families were retrieved.

## Verified prior results
Source instrument: LiteFinance XAUUSD_l. Current research export: 108 months, 2016-01..2024-12, 3,211,071 M1 rows, BID OHLC + spread field; no Ask OHLC/tick path. DEV 2016-2022, VAL 2023-2024; 2025+ lockbox unused.

1. Six common PA families previously audited: trend pullback/YTC, S/R breakout-retest, failed breakout/liquidity sweep, inside-bar breakout, pin bar, engulfing.
2. YTC is the strongest relative DEV candidate, but its edge collapses in VAL (1R -0.0032R, 2R +0.0162R, 3R +0.0349R); global 117-hypothesis review had zero Holm survivors; YTC Romano-Wolf survivors still failed DSR/PBO/cost gates.
3. S/R break-retest and liquidity sweep were negative in DEV and VAL. Inside bar was negative in DEV with only small gross-positive VAL variants. Pin bar was near-flat/negative. Engulfing reversed from weak DEV-positive to negative VAL.
4. Supplemental opinion experiment PA-OP-EXP0001 tested 11 new families / 33 target hypotheses, combined with 321 prior hypotheses = 354. Holm survivors 0/354; none of the 33 new hypotheses survived Romano-Wolf. Best overall DSR 0.9311 < 0.95; PBO 0.2698 > 0.25.
5. None of the supplemental families passed even the fixed-spread net DEV screen at 26 or 62 points. The report explicitly treats this as a fixed spread approximation, not exact Ask/tick replay.
6. Cup-and-handle was only an exploratory geometric lead: VAL n=131, future 20-bar return measured in ATR rather than R, with look-ahead/warm-up concerns in the detector; not an approved setup.
7. Plan B occurrence scan had 14,994 occurrences across 108 months / 3,211,071 M1 rows and zero candidates meeting the stricter criteria.

## Decision
No price-action setup is currently approved as profitable or EA-ready. Do not select YTC merely because it ranked best among weak candidates. Do not re-run the same six definitions unchanged on the same data; that would be duplicate testing.

## Remaining hypotheses that are not yet completed
The supplemental opinion report itself marks these as separate unfinished work:
- MetaFibo public-source long strategy, MF Squeeze, MF Engulfing.
- NDS 1-2-3/Flag and Node-to-Node displacement sequencing.
- Matrix Profile, SAX/SFA, constrained DTW, Shapelets and causal regime discovery.
- Mechanical Elliott/Gann only after causal rules are fixed.
- t+2 entry-delay stress, parent-event de-duplication, negative controls, path-level bootstrap, White Reality Check/Hansen SPA.
- Trailing stop, partial close, 2h/4h time-exit policies.
- Independent second-engine comparison and Ask/tick-level broker execution.

## Data and inference limitations
The 2016-2024 LiteFinance research export is BID-only OHLC plus a spread field; no Ask OHLC, no historical tick path, no exact timestamp-aligned broker fill replay. Existing batch results that used BID-only/zero spread are gross screening results, not net broker profitability. The spread field has zero and extreme outlier values that require a documented policy before cost replay. No synthetic bars or gap filling are allowed. Keep 2025+ lockbox untouched.

## References
- Six-family prior audit: research/xauusd-pa-lab-csv-20261231/research_runs/pa_lab_csv/PA_LAB_SIX_SETUP_PRIOR_RESULTS_AUDIT_20261231.md
- Implementation/method critique: research/xauusd-pa-lab-csv-20261231/research_runs/pa_lab_csv/PA_LAB_IMPLEMENTATION_AND_METHOD_REVIEW_20261231.md
- Supplemental AI-opinion report: research/chatgpt-opinion-supplemental-tests-20261231/research_runs/plan_a_price_action/05_OPINION_AUDIT/PA-OP-EXP0001/FINAL_REPORT.md

## Status
RE-AUDIT COMPLETE FOR AVAILABLE REPORT EVIDENCE; RAW OPINION VERBATIM RE-READ AND THE REMAINING METHODS ARE NOT COMPLETE. NO PROFITABLE SETUP APPROVED.
