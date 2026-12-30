# M09 — Bob Volman Forex Price Action Scalping Contract v0.3

Status: existing M1 implementations are low-fidelity proxies. Native-style 70-tick bar acquisition is being validated on an external Dukascopy XAUUSD feed; it is not LiteFinance-native.

## Correct method taxonomy

Bob Volman's book identifies seven entry setups:
1. DD — Double Doji Break
2. FB — First Break
3. SB — Second Break
4. BB — Block Break
5. RB — Range Break
6. IRB — Inside Range Break
7. ARB — Advanced Range Break

The 20-bar EMA is a central context reference across the method. DD, FB and SB are primarily with-trend/pullback setups; BB can appear in different market environments; RB, IRB and ARB address range structures and their breaks.

**Tipping Point is a trade-management/exit technique, not an eighth entry setup.** The previous M1 proxy called `volman_tipping_point_m1_proxy` a setup; that label is retained only for historical reproducibility and must not be interpreted as the book's Tipping Point exit method.

Concept references:
- Bob Volman, *Forex Price Action Scalping*, chapter 6 lists the seven setups: https://itsca-brokers.net/wp-content/uploads/2022/02/Bob-Volman-itsca-brokers-Forex-Price-Action-Scalping-an-in-depth-look-into-the-field-of-professional-scalping-2011.pdf#page=44
- First Break and Second Break descriptions: https://studylib.net/doc/25880313/bob-volman---forex-price-action-scalping
- Tipping Point is a trade management technique: https://studylib.net/doc/28433199/bob-volman-forex-price-action-scalping-a

## Chart/data fidelity

The source method uses 70-tick charts and detailed visual assessment of price action around the 20EMA, blocks, ranges, pullbacks and breakout structures. M1/M5 OHLC bars cannot reconstruct the 70-tick sequence. Therefore:
- Existing M1/M5 proxy results from PA-PA-BATCH-EXP0003 are not native Volman results.
- A Dukascopy XAUUSD tick feed can build external-feed 70-tick bars, but it is not LiteFinance XAUUSD_l and cannot prove broker-feed equivalence.
- Any external-feed results must be reported separately from LiteFinance-native M1 research.
- Full discretionary selection, round-number context, pressure, chart environment and management are not fully captured by deterministic code.

## Independent M1 proxy history

Historical proxy families:
- `volman_first_break_m1_proxy`: trend/pullback approximation.
- `volman_tipping_point_m1_proxy`: a compression-break approximation only; not the native Tipping Point exit technique.
These are retained in the earlier batch registry and must not be relabelled as full Volman setup performance.

## 70-tick research plan

The seven entry setups will be implemented as separate deterministic hypotheses on sequential 70-tick Bid/Ask quote bars:
- DD: two adjacent doji-like bars and break of their shared extreme.
- FB: first countertrend pullback bar break in the direction of a strong 20EMA-aligned trend.
- SB: second break after the first countertrend break fails, in the prevailing trend direction.
- BB: compact block with a clearly defined equal/near-equal boundary; trade boundary break.
- RB: established range with pressure into a boundary; trade range break.
- IRB: internal micro-range break while the larger range remains intact.
- ARB: after a range boundary break, either a tight cluster outside the boundary or a retest; trade the secondary signal-line break.

The above are deterministic research proxies for the seven named setups, not a claim to encode all discretionary rules. Each must have its own frozen contract, test and result.

## Risk/execution boundary for Plan A comparison

For cross-method comparability, the first tick-bar experiment will use Plan A's 0.5% risk, one position per candidate, max two trades per New York day, daily stop -2R, 1R/2R/3R targets, 0.5–2 ATR structural stop eligibility, London/NY AM session filters, 16:00 ET exit and stop-first ambiguity. This is a research comparison framework, not the exact discretionary exit protocol in Volman's book. Tipping Point exit management will be a separate registered experiment if implemented.

## Limitations
- External Dukascopy tick feed differs from LiteFinance XAUUSD_l.
- Tick bars use quote updates, not centralized exchange trades.
- Bid/Ask quotes must be retained and spread-aware fills used.
- Any missing hours, API-empty intervals, gaps or timestamp anomalies must be explicit in manifests.
- No profitable strategy claim until independent OOS, costs, multiple testing, nested walk-forward and lockbox gates pass.
