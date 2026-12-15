# G4 v2 — checkpoint pending independent reviewer feedback

**Checkpoint date:** 2026-12-15  
**Implementation branch:** `research/g4-simulator-v2`  
**Current implementation commit before this checkpoint:** `b926911de9f1fbd1a8a61ea2688f4e1b02b67477`  
**State:** PAUSED FOR REVIEW INPUT — DO NOT TREAT AS FINAL OR RESEARCH-CERTIFIED.

## User decision

The user wants the current work preserved now, intends to provide other reviewers' opinions later, and then wants the work completed. The correct sequence is therefore:

1. Preserve the current v2 code, 20-test suite, report, and all prior audit notes as the baseline.
2. Wait for the user's additional reviewer feedback; do not prematurely expand the simulator into portfolio execution or begin strategy backtests on this provisional engine.
3. When the user supplies the feedback, retrieve this checkpoint and the exact reviewer material, compare each comment against the implementation and existing audit, and classify it as: confirmed defect, valid missing requirement, assumption requiring a decision, duplicate/incorrect comment, or out-of-scope suggestion.
4. Update the design and decision log before changing code. Preserve disagreements and rejected suggestions with reasons.
5. Implement accepted corrections in this branch, add regression tests for each accepted defect/requirement, run the full suite, and perform an independent second-engine comparison.
6. Only after those gates pass, proceed to portfolio sequencing, broker/feed/cost calibration, and integration with audited XAUUSD data. No profitability claim without the complete research protocol and out-of-sample gates.

## Frozen baseline

- Simulator: `research-hub/simulator/g4_execution.py`
- Tests: `research-hub/simulator/tests/test_g4_execution.py`
- Technical report: `research-hub/simulator/G4_SIMULATOR_V2_REPORT.md`
- Existing independent protocol audit: `research-hub/method-reviews/2026-12-15-independent-protocol-audit.md`
- v2 source SHA-256: `f2cb8f11b70e27f9285becd6496881db46589b2f1917f9f05678b5dda63111b4`
- Test source SHA-256: `f9a32522c107e6174f790f0cb0821b76af44a40c58f6e37a8c9e84e0105e90e2`
- Previously recorded test result: 20/20 synthetic unit tests PASS; Python compilation PASS. This is not a market-data test.

## Review intake record

### Reviewer 2 — received 2026-12-15

- Exact Persian submission preserved in [independent reviewer 2 review](../method-reviews/2026-12-15-independent-reviewer-2.md).
- Main additions: ATR-normalized Close Matrix Profile discovery; Close-to-OHLC staged validation; SAX/Shapelets and DTW/HMM placement; BH + White Reality Check/SPA candidates; Triple Barrier, uniqueness weighting and sequential bootstrap; stationary bootstrap; block-shift signal permutation; proposed numerical acceptance thresholds.
- Preliminary disposition and mathematical cautions are documented in the review file. DSR/Newey-West, permutation validity, bootstrap design, CSCV block minimum, and numerical gates are not accepted unchanged.
- No G4 code changes at intake. Awaiting further reviewer opinions before consolidated design and implementation.

### Reviewer 3 — received 2026-12-15

- Attached source inspected: `Pasted text(9).txt` (713 lines; 55,540 bytes). The message separately names `XAUUSD_setup_discovery_protocol.md` (589 lines) and `quant_setup_tests.py`; those named artifacts were not available in the mounted files and have not been independently inspected or run.
- Intake and technical audit: [independent reviewer 3](../method-reviews/2026-12-15-independent-reviewer-3.md).
- Main contributions: six-layer L0–L5 architecture, operational preregistration and candidate budget, parallel Close/OHLC motif discovery, null and predictive-value filters, episode/trade/portfolio-level estimands, ex-ante regimes, hierarchical testing, and post-acceptance monitoring.
- Material issues recorded: supplied PSR code omits the square root of the variance adjustment in the denominator; expected-max-Sharpe assumes unit-scale zero-mean trials; PBO is underspecified/noncanonical as an OOS/IS ratio; WFE is unstable as a standalone gate; G5 is not CPCV or path bootstrap.
- No G4 code changes at intake. Awaiting further reviewer opinions before consolidated design and implementation.

### Reviewer 4 — PRISM report received 2026-12-15

- Source inspected: attached `Pasted text(10).txt` (501 lines, 6,584 words, 63,504 bytes), containing the full PRISM methodology report.
- Intake and detailed audit: [independent reviewer 4 — PRISM](../method-reviews/2026-12-15-independent-reviewer-4-prism.md).
- Main contributions: six-stage PRISM workflow, parallel motif/OHLC/theory discovery, ten-field mechanical setup schema, cost/execution realism, power planning, and combined statistical validation.
- Material corrections: current known archive does not support declaring the 2025-01..2026-11 Lockbox complete (July and October 2026 have known partial coverage); quote-side Bid/Ask fills plus separately deducted spread can double-count spread; session definitions must be DST-aware in local IANA zones; MinBTL examples need reconciliation; power numbers are iid approximations; thresholds conflict with earlier project gates.
- The companion `quant_setup_tests.py` was not attached and has not been run. No backtest/Lockbox access and no G4 changes.
- Reviewer 4 intake only; final design remains paused until all opinions are collected.

When additional opinions arrive, record each reviewer/model, exact source or pasted response, date, concrete claim, reproducibility evidence, decision, implementation/test reference, and unresolved disagreement here or in a linked review file.

## Explicit non-claims

- No XAUUSD candles were used or changed.
- No historical backtest or profitability assessment was run.
- v2 is a single-trade execution component, not a portfolio backtester.
- It is not certified for research backtests or live trading.
- The current state is intentionally paused for independent review, not abandoned or forgotten.

## Resume instruction

When the user says they have supplied all reviewer opinions or asks to resume, continue from this checkpoint and preserve the existing baseline. Do not restart from scratch, repeat the completed conceptual audit, or ask the user to restate the known project context.


### Reviewer 5 — received 2026-12-15

- Full Persian submission received directly in the conversation: “طرح مستقل پژوهش برای کشف ستاپ‌های XAUUSD”.
- Intake: [independent reviewer 5](../method-reviews/2026-12-15-independent-reviewer-5.md).
- Main contributions: causal motif discovery → event study → mechanical setup → chronological Walk-Forward → one sealed Lockbox; explicit feature `available_at`; fair matched baselines; Close-first exploratory discovery followed by OHLC/Bid/Ask validation; time-block and paired bootstrap; conditional/block permutation; and explicit M1 intrabar and OTC tick-volume limitations.
- Strong overlaps with earlier opinions are documented separately from distinct contributions and unresolved design choices. No numerical acceptance thresholds are imposed by this reviewer.
- No project data, current G4/G5 code, backtest, Validation, or Lockbox was inspected. No G4 code changes. Continue waiting for the user's remaining opinions before consolidated design/implementation.


## Consolidated review status — 2026-12-15

The user asked for a complete synthesis of the five independent opinions. The synthesis is preserved at [consolidated five-reviewer final opinion](../method-reviews/2026-12-15-consolidated-five-reviewers-final-opinion.md). It is a methodology/design review, not a final approved preregistration. The principal recommendations are dual parallel Close/OHLC discovery tracks; separate event-study and executable-portfolio estimands; a finite immutable trial ledger; distinct roles for Triple Barrier/CUSUM/purging/embargo/simulator/portfolio engine; no universal numeric gates before power/economic design; and one sealed Lockbox after fresh coverage QA.

A further static review of current G4 v2 identified an untested edge case: when the executable exit quote opens beyond the target and later reverses through the stop in the same bar, the current conservative both-hit branch chooses stop-first even though the open establishes target-before-stop ordering. Also, quote-crossing/spread consistency is not validated, and target fills assume execution on touch without queue/non-fill modeling. Do not use G4 v2 for strategy conclusions until these issues are resolved, adversarial tests are added, and portfolio-level execution is independently verified. No code was changed in this synthesis.
