# M09 Bob Volman — PA-M09-EXP0005 result review

Date: 2026-12-31
Status: COMPLETED_PROVISIONAL_EXTERNAL_FEED_70TICK_VOLMAN_PROXY
Workflow: https://github.com/saeid751/xauusd-research-backtest/actions/runs/52839483656
Artifact: 18289942280 (plan-a-m09-volman-70tick-exp0005-2016-2024), 243,591,821 bytes
Branch: research/plan-a-independent-hypothesis-tests-20261230

## Source and bar-build audit

- Dukascopy XAUUSD external Bid/Ask quote feed; it is not LiteFinance XAUUSD_l and no broker equivalence is claimed.
- 108/108 monthly source files, 2016-01 through 2024-12.
- 420,194,663 quote rows; 6,001,629 complete sequential 70-quote bars.
- All complete bars contain exactly 70 quote updates; the bar IDs are contiguous and ordered.
- Duplicate timestamp rows reported: 0.
- Inactivity threshold: reset carry after gaps greater than 15 minutes.
- 2,331 gaps exceeded 15 minutes (530 exceeded 2 hours; 474 exceeded 24 hours); 80,618 partial carry ticks were discarded at those gaps, plus 15 trailing ticks at finalization. No synthetic bars or forward-filled quotes.
- The maximum gap was 274,529,107 ms (2020-12-24 to 2020-12-27), consistent with a multi-day closure/weekend interval.

## Seven separate setup results

All results below are independent deterministic proxies, not exact discretionary replication. Values are mean R / profit factor; trade counts are shown DEV / VAL.

| Setup | 1R DEV / VAL | 2R DEV / VAL | 3R DEV / VAL |
|---|---|---|---|
| DD Double Doji | 919 / 238; -0.593 / -0.496; PF 0.255 / 0.337 | 919 / 238; -0.582 / -0.433; PF 0.324 / 0.466 | 919 / 238; -0.591 / -0.513; PF 0.342 / 0.416 |
| FB First Break | 1,395 / 519; -0.508 / -0.395; PF 0.326 / 0.434 | 1,395 / 518; -0.475 / -0.398; PF 0.424 / 0.502 | 1,393 / 517; -0.472 / -0.373; PF 0.457 / 0.557 |
| SB Second Break | 2,746 / 896; -0.588 / -0.525; PF 0.259 / 0.312 | 2,741 / 895; -0.582 / -0.537; PF 0.324 / 0.365 | 2,739 / 895; -0.603 / -0.540; PF 0.331 / 0.390 |
| BB Block Break | 2,752 / 823; -0.495 / -0.441; PF 0.338 / 0.388 | 2,750 / 822; -0.494 / -0.464; PF 0.406 / 0.436 | 2,748 / 822; -0.485 / -0.455; PF 0.444 / 0.473 |
| RB Range Break | 3,612 / 1,032; -0.886 / -0.835; PF 0.060 / 0.090 | 3,612 / 1,032; -0.885 / -0.840; PF 0.080 / 0.113 | 3,612 / 1,032; -0.889 / -0.845; PF 0.085 / 0.121 |
| IRB Inside Range Break | 685 / 128; -0.571 / -0.469; PF 0.273 / 0.362 | 685 / 128; -0.601 / -0.555; PF 0.306 / 0.349 | 685 / 128; -0.615 / -0.531; PF 0.320 / 0.398 |
| ARB Advanced Range Break | 2,357 / 800; -0.521 / -0.462; PF 0.315 / 0.368 | 2,353 / 798; -0.510 / -0.406; PF 0.390 / 0.494 | 2,353 / 798; -0.517 / -0.378; PF 0.412 / 0.552 |

Totals: 43,370 DEV trades and 13,297 VAL trades (56,667 total). All 21 DEV family/target mean returns are negative; all 21 VAL means are negative. There are zero positive DEV screen flags.

## Statistical and execution checks

- All M09 tests passed before execution; all portfolio trade QA checks passed with zero violations.
- DEV moving-block bootstrap + Holm: 0/21 significant; no cost-stress survivor.
- Romano–Wolf: 0/21 survivors.
- DSR: all reported estimates 0.0000; no candidate.
- CSCV PBO: 0.0198 (low selection-overfit estimate for this fixed candidate set, but irrelevant to profitability because all candidates have negative mean R).
- Five rolling-origin folds selected no candidate (0/5).
- VAL is holdout descriptive only; 2025+ lockbox was not downloaded or used.

## Verdict and limitations

**The seven tested deterministic 70-tick proxies are rejected by this experiment; no Volman setup is approved.** The results are strongly negative in both DEV and VAL, not merely underpowered. This does not prove the full discretionary Bob Volman method is unprofitable: visual judgment, full chart context, exact book rules and discretionary management are not fully encoded.

The feed is external Dukascopy, not LiteFinance XAUUSD_l. Observed Bid/Ask spread was used for fills, but commission, latency, additional slippage and sourced high-impact-news exclusions were not calibrated. The experiment does not establish broker-equivalent performance.

Next: retain all seven independent negative results; do not combine them into another setup. Add the 21 family/target hypotheses to the global multiple-testing universe (300 + 21 = 321), rerun global correction, and continue the separate cost-aware LiteFinance replay once XAUUSD_l SYMBOL_POINT is verified.

## Direction and exit-path sanity diagnostic

A second independent grouping of the immutable trade list shows that the negative result is not isolated to one trade direction:
- Every setup has negative mean R for both long and short trades in DEV and VAL.
- All 56,667 trades exited by SL or TP; there are no unreported TIME exits in this result set.
- Example: FB VAL mean R was -0.291 short and -0.488 long; RB VAL was -0.818 short and -0.863 long. The other five families are also negative on both sides.
- Stop-first ordering was applied on each 70-tick bar; long exits use Bid and short exits use Ask. The trade QA passed.

This reduces the likelihood that the aggregate loss is caused only by one direction or one exit label, but does not validate the proxy definitions as a faithful discretionary reproduction.
