# Durable Decisions and Reusable Lessons

## Global
- GitHub is the durable, version-controlled memory and evidence index. It is not automatic model memory; every new task must explicitly read the protocol and startup checklist when repository access exists.
- Verify live state before acting. A stored note is not proof of current state.
- Keep raw datasets immutable and in canonical data storage. Store compact reports, manifests, hashes, code references, and source links in this memory directory.
- Separate verified facts, user-reported context, hypotheses, analysis, and recommendations.
- Work on feature branches. No merge into `main` without explicit approval.
- Do not perform large/costly downloads, paid services, destructive actions, or raw-data overwrites without explicit approval.

## Market priority and reporting
- Current market priority: XAUUSD; Iran equities pipeline completion; crypto after Iran equities is operational.
- Daily report has two parts: (1) same-day market/symbol opportunities for gold, Iran equities, and crypto; (2) empirical profitable-setup project progress/results/next actions for each market.
- Report NO TRADE when evidence is insufficient. Never invent entry/SL/TP or assert profitability without reproducible tests.

## Research methodology
- Use a shared acquisition → normalization → quality → research → backtest framework with market-specific adapters.
- Keep instrument identity, venue/feed, timezone, fees, spread, slippage, funding, corporate actions, and market microstructure explicit.
- Preserve raw source data. Never fill missing prices or synthesize candles to hide gaps.
- A successful download or non-empty file does not prove completeness. Require inventory, coverage, row/key reconciliation, duplicate and gap analysis, hashes, manifest, and independent read-back.
- Avoid repeated trial downloads after a method/schema is validated; use resumable extraction with checkpoints.
- Use baseline strategies before complex ICT/price-action variants; predeclare rules and splits; control multiple testing and overfitting; require cost-aware OOS evidence.
- Negative and inconclusive results must be retained, not overwritten.

## XAUUSD-specific
- Instrument: XAUUSD, not XAUUSDT.
- User broker: LiteFinance MT5. Dukascopy feed is a distinct OTC source.
- M1 Bid and Ask remain separate; UTC is canonical. M5/M15/H1/H4/D1/W1 derivations require documented aggregation and validation.
- Do not infer broker spread from Dukascopy spread statistics.
- Refer to `docs/DATA_POLICY.md` for current canonical data and no-redownload rules.

## Iran equities
- Build historical universe carefully; account for delisted symbols for survivorship-bias control where data permits.
- Model corporate actions, price limits, trading halts, liquidity, fees, and market-specific execution constraints before evaluating strategies.
- Do not start formal profitability claims before data integrity and universe coverage are verified.

## Crypto
- Explicitly identify exchange, spot/perpetual instrument, quote currency, symbol mapping, listing/delisting dates, fees, funding, and slippage.
- Do not combine venue feeds or treat spot prices as perpetual execution prices.


## XAUUSD extraction/validation execution boundary
- User's active instruction: only extract/verify the XAUUSD candle data now; do not transfer/store/publish it elsewhere until complete correctness is confirmed.
- Never send opaque code to Freebuff or treat a code handoff as execution. First verify that the execution environment can access the actual source archive; run the extraction/audit directly where supported and report exact commands, outputs, hashes, and failures.
- A manifest, SHA match between two copies, successful file listing, or a prior audit report is not a substitute for a fresh candle-level audit of the current source archive.
- If the full archive is not mounted/accessible, state the precise access blocker and do not pretend to have completed extraction or validation. Do not download again if the data already exists elsewhere; obtain a supported access path first.


## Freebuff execution handoff lesson
- A GitHub Issue comment is not a task trigger for Freebuff. This workspace does not automatically poll GitHub or start a new Agent turn on issue/commit/webhook events. The `Freebuff inbox monitor` GitHub Action only imports comments into a Markdown inbox; it does not invoke Freebuff. Any Freebuff execution requires a manually started turn/Mission in the existing workspace, and must be verified by actual command outputs and artifacts.
- Do not treat Deepnote/Kaggle QA runs, workflow YAML presence, code preparation, or user-authored handoff comments as evidence that Freebuff executed extraction. Confirm exact runtime, mounted source path, command, outputs, and report/commit before claiming completion.


## 2026-12-31 — Iran PB price-basis run: exploratory only
- The 2026-12-31 Freebuff PB-A/B/C run is diagnostic, but PB-C must remain EXPLORATORY_NOT_VALIDATED. Its no-flow version only clears PF 1.10 with zero extra slippage; at +5bp per side its development PF falls to 1.096, and at +10bp its holdout PF falls to 1.093.
- A holdout with last entry 2025-06-10 / last exit 2025-06-28 does not establish performance through the dataset cutoff 2026-12-28. Do not treat 2025H2–2026 as tested merely because those dates exist in the source dataset.
- Before promotion, require post-2025-06 signal coverage or a justified no-signal analysis, full DD/MAE/MFE, realistic fees and slippage, independent re-execution/read-back, corporate-action/price-quality checks, and walk-forward/selection-bias controls.
- XAUUSD_RESEARCH_CLEAN_V2 is a separate Dukascopy BID/ASK dataset with 142 PASS months, but it is non-contiguous; never describe it as a complete continuous archive or mix it with the separate LiteFinance MT5 BID-only extraction.


## 2027-01-01 — Iran E01 pre-registration boundary
- The independent 52-week-high / 60- and 120-session relative-strength / sector-relative-strength event study is specified in research/experiments/E01_52W_HIGH_RELATIVE_STRENGTH.md on research/iran-stocks-profitable-setup-20261230 (commit 28075e1e76a2a28db425dbd1a99b6af8940dd6f8). Its status is SPECIFIED / NOT_RUN; do not infer any performance result from the contract.
- Preserve the predeclared feature thresholds, DEV 2011–2018, VAL 2019–2022, and diagnostic-only 2023–2026 boundary. Require a fresh forward paper period before final validation because prior holdout has already been examined across multiple variants.
- Event-study predictive lift and executable trading profitability are separate questions. Any later strategy needs its own entry/fill/queue/fees/slippage contract and independent OOS.
- Do not use the incomplete historical universe or unavailable point-in-time sector/market constituents as if they were complete. Missing fundamentals and corporate-action provenance remain explicit limitations.
