# G4 execution simulator v2 — implementation and unit-test report

**Date:** 2026-12-15  
**Status:** IMPLEMENTED; UNIT TESTS PASS; NOT YET VALIDATED AGAINST MARKET DATA OR A SECOND INDEPENDENT ENGINE.

## Scope

Replaced the supplied G4 single-trade reference sketch with a deterministic Bid/Ask-aware simulator and hand-computed unit tests. This is a single-trade execution component, not a portfolio backtester and not evidence that any strategy is profitable.

## Execution contract

- Signal confirmation occurs at bar t; earliest entry is the open of bar t+1. The ambiguous `available_bar` field is replaced with `confirmation_bar`.
- Long entry: Ask open; long exits: Bid.
- Short entry: Bid open; short exits: Ask.
- Stop/target levels are evaluated on the executable exit side.
- A stop touched alone always exits, irrespective of `conservative_intrabar`.
- If both stop and target are touched in one OHLC bar, default is conservative stop-first; optional optimistic mode selects target. OHLC alone cannot establish intrabar order.
- A stop-market gap fills at the worse executable open, not the stale stop level.
- A target-limit gap receives price improvement at the executable open; target fills have no adverse slippage in this simplified model.
- Entry, stop-market, and time-exit slippage are separate tick parameters. Commission, swap, partial fills, latency, market impact and portfolio constraints are not modeled.
- Bid/Ask already encode spread; do not subtract spread again.

## Defects corrected from supplied G4

1. Short stop/target checks now use Ask high/low, not Bid.
2. Long entry-bar stop detection uses executable Bid, not Ask low.
3. Stop-only touches cannot be ignored in optimistic intrabar mode.
4. Gap-through-stop fills use the worse executable open plus adverse stop slippage.
5. The next-bar rule is explicit and named by `confirmation_bar`.
6. The unused `entry_ref` field was removed; execution reference prices come from the actual executable quote.
7. OHLC numeric/finite/geometry checks and input validation were added.

## Files

- `research-hub/simulator/g4_execution.py`
- `research-hub/simulator/tests/test_g4_execution.py`

## Verification performed

Command:
```bash
python -m unittest discover -s research-hub/simulator/tests -v
python -m py_compile research-hub/simulator/g4_execution.py research-hub/simulator/tests/test_g4_execution.py
```

Result: **20/20 unit tests PASS**; Python compilation PASS.

Coverage includes long/short quote sides, Ask-side short stops, stop-only touch in both modes, both-hit conservative/optimistic cases, entry-bar and later-bar stop gaps, adverse slippage, target gap price improvement, time exits, inclusive expiry, no eligible entry, invalid OHLC, and invalid barrier ordering.

SHA-256:
- `g4_execution.py`: `f2cb8f11b70e27f9285becd6496881db46589b2f1917f9f05678b5dda63111b4`
- `test_g4_execution.py`: `f9a32522c107e6174f790f0cb0821b76af44a40c58f6e37a8c9e84e0105e90e2`

## Important limitations / next gates

- These tests use synthetic, hand-constructed bars only. No XAUUSD historical candles were read, downloaded, or modified.
- No strategy backtest, performance metric, or profitability claim was produced.
- The module models one trade in isolation. Portfolio concurrency, position sizing, stop/target validity under broker-specific order rules, partial fills, commission/swap, and actual LiteFinance execution calibration remain outside scope.
- Gap and target-limit behavior is an explicit research assumption and must be reconciled with broker execution evidence before using it as a live-fill proxy.
- Before strategy research, add a second independently written reference implementation and compare both on a fixed adversarial fixture set; then add portfolio-level sequencing and the project's feed/cost contract.

## Decision

The supplied G4 reference code is **not to be used**. This v2 implementation is suitable for continued simulator engineering and isolated unit testing only. It is not yet certified for research backtests or live execution.
