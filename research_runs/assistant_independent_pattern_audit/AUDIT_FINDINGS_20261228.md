# Independent code audit — LiteFinance XAUUSD_l pattern discovery
Date: 2026-12-28
Branch: research/assistant-independent-pattern-audit-20261228
Reviewed source: scripts/path_b/discover_litefinance_classic_swing_patterns.py
Reviewed workflow run: 52327781182
Reviewed artifact: litefinance-classic-swing-patterns-20261228 (201,351,975 bytes; SHA-256 4d67506715446780445cc2b4ccd66eefb5320dbf99096485886be835b63fc603)

## Verified facts
- The workflow completed successfully and its artifact exists.
- The script loads 108 monthly M1 files for 2016-01 through 2024-12, not all 188 archive months.
- It derives M5, M15, M30, H1, H4 and D1 from M1; M1 is also analyzed.
- It explicitly excludes 2025 onward.
- Four pivot configurations are run: (radius, prominence ATR) = (2,0.75), (3,1.0), (5,1.5), (8,2.0).
- The detector contains ten named families: Double Top/Bottom, Triple Top/Bottom, Head & Shoulders / Inverse, Cup & Handle, Symmetrical / Ascending / Descending Triangle.
- Pivot confirmation is delayed by the right radius and the event confirmation index is derived from pivot confirmation indices. This is a useful anti-lookahead design element.

## Important limitations found directly in source
1. The 1,529,491 rows are raw detections, not independent patterns. The same geometry can be counted across overlapping windows, timeframes and four parameter configurations. No cross-configuration or cross-timeframe deduplication is performed in this script.
2. There is no trade-level execution simulator. The reported forward returns are close-to-close changes after a detected event; they are not entry/stop/target outcomes.
3. No structural stop, R-multiple target, SL-first intrabar handling, position concurrency, daily risk limit, time exit, or transaction-cost model is implemented.
4. There is no nested walk-forward, multiple-testing correction, DSR, PBO, WFE, confidence interval or negative-control analysis.
5. The script is BID-only. It cannot establish executable net profitability or model ASK-side execution costs.
6. Only ten pattern families are implemented. Flags, pennants, channels, wedges, rectangles, rounding structures, diamonds and broadening formations are explicitly absent from this detector.
7. Symmetrical triangles are recorded as NEUTRAL and do not receive a directional breakout signal in the current add logic.
8. The Cup & Handle condition is a simple four-pivot heuristic; it does not validate the full rounded cup profile, handle duration/depth, prior trend or breakout quality.
9. quality_heuristic and shape_strength_atr are heuristic geometry scores, not calibrated probabilities or evidence of predictive power.
10. The workflow's synthetic tests establish selected code-path behavior only; they do not establish detector precision on real market data.

## Correct interpretation
The successful run establishes that the pipeline processed its defined DEV/VAL dataset and emitted candidate events. It does not establish that the 1.53m detections are unique, visually valid chart patterns, or profitable trading setups. No optimal TP/SL can be inferred from this artifact.

## Next implementation required
- Build a complete visual catalogue (schematic plus real OHLC examples) for all named classic formations.
- Add causal detectors for missing classical families and report precision/false positives from blinded visual samples.
- Deduplicate by event geometry/time and consolidate parameter/timeframe variants.
- Discover unlabeled shape/path clusters without using future returns as clustering labels; require independent recurrence in both DEV and VAL.
- Define executable entries after confirmation, structural stops beyond pattern extrema plus ATR buffer, and compare TP 1R/1.5R/2R/3R with SL-first handling.
- Enforce one concurrent position, 0.5% risk, max two trades/day, daily stop -2R and 16:00 New York time exit.
- Treat spread-zero as a clearly labeled assumption only; no fabricated ASK, slippage or commission.
- Apply walk-forward validation and multiple-testing controls before using the term profitable.
- Keep 2025+ locked away from all discovery, parameter selection and ranking.

No raw data was changed. No files in the main branch were modified.