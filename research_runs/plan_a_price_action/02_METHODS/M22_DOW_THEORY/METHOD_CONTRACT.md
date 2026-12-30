# M22 — Dow Theory (single-instrument swing-structure adaptation)

## Scope and fidelity boundary
Classical Dow Theory uses primary, secondary and minor trends; HH/HL and LH/LL swing sequences; a trend remains valid until a confirmed reversal. Traditional Dow confirmation between the Industrial and Transportation averages cannot be reproduced on a single XAUUSD instrument. M22 is therefore explicitly a **Dow-inspired single-market adaptation**, not strict classical Dow Theory.

## Frozen operational proxies
- Instrument/source: LiteFinance XAUUSD_l M1 BID; H1 signal bars; next-observed M1 execution.
- DEV 2016–2022; VAL 2023–2024; 2025+ lockbox untouched.
- Primary swing continuation: last two confirmed highs and lows both rise (bull) or fall (bear), with correct swing chronology; signal on H1 close beyond the latest confirmed reaction high/low.
- Secondary reaction entry: in an established HH/HL or LH/LL structure, a completed reaction retraces 1/3–2/3 of the prior swing and then an H1 close resumes through the immediately preceding bar; reaction pivot must be confirmed before signal.
- Confirmed reversal: previous swing sequence establishes the prior trend; a lower high plus lower low (or higher low plus higher high) forms; only a close beyond the new reaction extreme confirms reversal.
- Swing pivots use left/right=2 confirmation bars; no pivot is used before confirmation.
- Stop: last confirmed opposing H1 swing; reject risk outside 0.5–2.0 H1 ATR. Targets 1R/2R/3R; risk 0.5%; max 2 trades/day; daily stop -2R; London 02–05 ET / NY AM 07–10 ET; flatten 16:00 ET; stop-first.

## Limitations
- Single-market adaptation cannot apply the classical Industrial/Transportation average confirmation.
- H1 pivot rules are a mechanical proxy for secondary reactions and primary trend; time-scale definitions are not exact historical Dow Theory.
- No volume confirmation, independent Ask, calibrated spread/commission/slippage/swap/latency, news exclusion or lockbox validation.
- High correlation with existing M01/M03/M07 and M20 structures; global multiple-testing correction is mandatory.

## Source taxonomy
- StockCharts ChartSchool, Dow Theory: primary, secondary and minor trends; HH/HL and LH/LL; trend remains until confirmed reversal: https://chartschool.stockcharts.com/table-of-contents/market-analysis/dow-theory
- BabyPips Forexpedia: HH/HL and LH/LL trend structure and cross-average confirmation in classical Dow Theory: https://www.babypips.com/forexpedia/dow-theory
- Dukascopy educational overview: application of Dow Theory to FX and the distinction between primary and secondary trends: https://www.dukascopy.com/swiss/english/marketwatch/articles/dow-theory/

These sources establish the framework, not profitability.
