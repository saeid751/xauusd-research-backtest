# Plan B stop-timeframe eligibility diagnostic

**Date:** 2026-12-29  
**Status:** Eligibility diagnostic completed; no new PnL simulation  
**Branch:** `research/plan-b-full-patterns-confluence-20261229`

## Scope and input integrity

The analysis reused the already available frozen artifacts; it did not download the 79 MB source archive again.

- Pattern-event artifact: `litefinance-classic-swing-patterns-20261228.zip`, SHA-256 `4d67506715446780445cc2b4ccd66eefb5320dbf99096485886be835b63fc603`.
- Strict confluence replay artifact: `path-b-strict-confluence-portfolio-20261229.zip`, SHA-256 `5c289f3a9cad5d6ad031785ac6334a5a4b31aa537c50455474ebc628b62a2713`.
- Universe: 767 chains (596 DEV, 171 VAL); 1,371 unique pattern-event rows were retrieved by their stable CSV row IDs.
- Event identity checks (timeframe, split, direction, pattern and breakout timestamp) passed.
- Every pivot index was at or before its event confirmation index, and confirmation index was at or before breakout index. **Zero timing-order violations** were found.

## Stop definitions compared

For each M30, M5 and M1 event in every chain, two stop anchors were evaluated:

1. **Pattern extreme:** lowest pivot for LONG / highest pivot for SHORT (the original simulator's broad pattern-extreme method).
2. **Latest protective swing:** most recent local pivot low for LONG / local pivot high for SHORT in the confirmed pivot sequence.

Both use a buffer of 0.25 ATR from the relevant structure timeframe. Candidate risk distance is measured from the M1 event's `entry_close` field. This is a screening proxy, not the exact next eligible M1 bar open used by the account simulator.

Eligibility is positive risk distance between 0.5 and 2.0 ATR inclusive. For M5/M30 structures, both local-timeframe ATR and M1 ATR normalization are reported.

## Main result: latest protective swing, normalized by its own timeframe ATR

| Split | Structure | Eligible chains | Median risk | P25–P75 risk |
|---|---:|---:|---:|---:|
| DEV (596) | M1 | 41 (6.9%) | 3.51 ATR | 2.65–4.46 |
| DEV (596) | M5 | 56 (9.4%) | 3.18 ATR | 2.58–4.39 |
| DEV (596) | M30 | 44 (7.4%) | 2.88 ATR | 2.46–3.73 |
| VAL (171) | M1 | 11 (6.4%) | 3.57 ATR | 2.78–4.58 |
| VAL (171) | M5 | 12 (7.0%) | 2.99 ATR | 2.39–3.96 |
| VAL (171) | M30 | 17 (9.9%) | 3.13 ATR | 2.29–3.92 |

The latest-swing anchor increases the count of candidate chains inside the 0.5–2 ATR band compared with using all pivots as the stop anchor. It does **not** make most chains eligible: the median risk remains above 2 ATR for every split/timeframe combination.

## Critical distinction: M5/M30 stop distance in M1 ATR

When M5/M30 structural stop distances are normalized to M1 ATR, **zero of 767 chains** fall inside the 0.5–2 M1 ATR band under the latest-swing rule.

| Split | M5 median risk in M1 ATR | M30 median risk in M1 ATR |
|---|---:|---:|
| DEV | 7.54 | 14.43 |
| VAL | 6.83 | 12.88 |

Therefore, a higher-timeframe structural stop is not compatible with a hard maximum of 2 **M1 ATR** in this candidate universe. M5/M30 appear to yield slightly more candidates only when the 0.5–2 band is defined in their own timeframe ATR units. These are different risk contracts and must not be conflated.

## Pattern-extreme baseline

Using all pattern pivots as before, and the M1 event close proxy:

- M1: 9/596 DEV and 1/171 VAL eligible.
- M5: 13/596 DEV and 0/171 VAL eligible when normalized to M5 ATR.
- M30: 1/596 DEV and 0/171 VAL eligible when normalized to M30 ATR.

These are candidate eligibility counts, not account-level executed trade counts. Small differences from the previous account replay are expected because that replay used the next M1 bar open, whereas this diagnostic uses `entry_close`.

## Buffer sensitivity (latest protective swing)

A zero-buffer diagnostic would raise the eligible counts to DEV/VAL: M1 68/16, M5 93/24 and M30 101/36. The existing 0.25 ATR buffer reduces these to 41/11, 56/12 and 44/17 respectively. This is sensitivity information only; zero buffer is not adopted as a new stop rule.

## Conclusion

The low trade count is not explained solely by taking the most distant pivot in a pattern. Switching to the latest protective swing improves eligibility, but the typical stop still exceeds 2 ATR. M5/M30 stops become plausible only if the ATR cap is measured on the same timeframe; if the user's cap is specifically 2 M1 ATR, higher-timeframe stops fail that contract in this sample.

**No profitability conclusion can be drawn.** This diagnostic did not load raw M1 OHLC, replay stop/target paths, simulate account-level position locking, or calculate PnL. It is not a reason to loosen the stop cap or select a timeframe. The next valid comparison requires a full M1 replay of the alternative stop anchors and a clearly frozen ATR normalization contract.

## Reproducibility

- Script: `scripts/path_b/diagnose_stop_timeframes.py`
- Aggregate output: `reports/path_b_litefinance/stop_timeframe_summary_20261229.csv`
- Candidate-level output is included in the downloadable diagnostic bundle.
- Local diagnostic bundle SHA-256: `bc2da37df62aee9070159301c12e504881c0fbb8b78b2badac199db3e6dbd849`.


## Related prior workflow checked, but not pooled

The repository already contains a separate `structural_sl_tp` workflow (run 52282409166). Its code tests M1/M5 motif candidates from a different DEV-prototype/occurrence universe, places the stop at the whole pattern-window low/high, and evaluates break-even/trailing variants. It does not use the 767 classic-pattern M30→M5→M1 chains, does not include M30 structures, and does not apply the 0.5–2 ATR stop-distance gate or the same account-wide position lock. Its results are therefore not pooled into this diagnostic or treated as a substitute replay. This avoids mixing two different Plan B signal contracts.
