# Security, Research Runtime, and Deployment Roadmap

**Status:** PLANNED — architecture decision and release gates; no strategy has yet passed validation and no trading application is authorized for live execution.

## 1. Environment and security decision

Separate the canonical archive, source control, and compute runtime. Do not treat any single cloud workspace as the only copy.

### Recommended arrangement

1. **Canonical raw archive:** retain the immutable Bid/Ask source files in a user-controlled location with device encryption, a separate backup, and restricted account access. Do not place broker passwords, API keys, account identifiers, or other credentials beside the research data.
2. **Source code and documentation:** use the private GitHub repository `saeid751/xauusd-research-backtest` for code, specifications, manifests, tests, and small non-sensitive samples. Keep large raw archives out of Git history unless a deliberate storage decision is approved. A private repository is not a secrets vault: never commit tokens or credentials, even to a private repository. Use narrowly scoped secrets only in the relevant trusted automation, and rotate any credential exposed in source or logs.
3. **Analysis runtime:** use an isolated runtime with read-only access to the canonical archive where possible. Kaggle may be used for compute only after confirming the dataset is private, the notebook is private, and sharing/collaborator settings are correct. Do not publish a notebook that could expose proprietary code, private metadata, or outputs. Never put credentials in notebook source or output.
4. **Freebuff:** treat as an execution workspace, not the canonical archive or secrets store, until its current data retention, access controls, secret handling, network access, and workspace isolation have been verified from its current official documentation/settings. Do not assume its security properties.
5. **No redundant transfers:** inventory existing data in place first. No re-download, full copy, new paid storage, or heavy processing without checking what already exists and obtaining approval where required.

### Environment assessment

| Environment | Appropriate role | Security position / limitation |
|---|---|---|
| User-controlled encrypted storage | Canonical raw archive and backup | Best control over access and retention, provided device encryption, account security, and independent backup are enabled. |
| Private GitHub repository | Versioned code, tests, docs, manifests | Good for controlled collaboration and audit trail; not a secrets vault and not ideal for the full tick/candle archive. |
| Kaggle private Dataset + private Notebook | Optional cloud analysis | Can support private datasets and notebooks, but dataset and notebook visibility/sharing are separate settings. Verify both before uploading or running. |
| Freebuff workspace | Optional task execution | Security posture not independently established in this plan; use least privilege and non-sensitive data until verified. |

**Decision:** keep the raw archive under user control; keep code and project history in private GitHub; use Kaggle only as an optional, explicitly private compute environment. This is a risk-based recommendation, not a claim that any provider is risk-free.

## 2. PD-00 research gates before implementation

1. Inventory existing archive in place; verify file paths, sizes, headers, Bid/Ask separation, timestamps, coverage, duplicates, gaps, and integrity.
2. Freeze the raw source; derive normalized data, timeframe bars, line views, and candle features without modifying raw files.
3. Define pattern rules with causal event time and confirmation/availability time. No look-ahead, no future-confirmed pivots used before confirmation.
4. Discover candidate patterns on Development data only; select and freeze definitions/parameters on Validation data.
5. Keep Lockbox untouched until the strategy and execution assumptions are frozen.
6. Validate cost-adjusted expectancy, uncertainty, sample size, multiple-testing risk, parameter stability, regime sensitivity, and walk-forward performance. A high win rate alone is not acceptance.
7. Require a separate forward/demo phase before any live deployment. Record broker symbol specifications, Bid/Ask, spread, commission, swaps, slippage, execution timing, and session/time-zone behavior.

No candidate becomes a “successful setup” merely because it looks good on a chart or performs well in-sample.

## 3. Productization: one specification, platform-specific implementations

After a setup passes the research and forward-test gates, create versioned deliverables from one platform-neutral strategy specification:

- **Shared strategy specification:** exact entry/exit conditions, causal timing, timeframe dependencies, stop/target logic, risk limits, session filters, news filters, position rules, and broker execution assumptions. Include test vectors and expected signal timestamps.
- **MetaTrader 5:** implement a custom **MQL5 Indicator** for visual signals/levels and a separate **MQL5 Expert Advisor (EA)** for optional order execution. The indicator must never send orders. The EA must include explicit risk controls, order validation, duplicate-signal protection, logging, and a master AutoTrading-off / dry-run mode.
- **TradingView:** implement a **Pine Script indicator** for chart visuals and alerts, plus a separate **Pine Script strategy** for TradingView's broker-emulator backtests and simulated orders. TradingView strategy results are simulations, not proof of broker fills.
- **Live execution from TradingView:** alerts only generate events. If automated broker execution is later required, design and security-review a separate webhook/bridge service and broker adapter; do not imply Pine Script directly becomes an MT5 EA or that a TradingView alert itself places a broker order.
- **Parity testing:** compare MQL5 and Pine signal timestamps, direction, entry/exit levels, and state transitions against the shared test vectors. Document unavoidable differences in data feed, session, bar construction, intrabar calculation, and fill model.
- **Release artifacts:** source files, compiled/build instructions, version, commit SHA, file hashes, changelog, parameter preset, test report, known limitations, and rollback procedure.

## 4. Release stages

| Stage | Deliverable | Exit condition |
|---|---|---|
| R0 | Frozen setup specification | Definitions and timing rules unambiguous |
| R1 | MT5 indicator + TradingView indicator | Visual/signal parity tests pass |
| R2 | MT5 EA + TradingView strategy | Risk, order-state, and simulated execution tests pass |
| R3 | Demo/forward deployment | Predefined forward-test criteria pass with no critical defects |
| R4 | Controlled live release (optional) | Explicit user approval, broker-specific checks, risk caps, monitoring, and rollback ready |

Live trading is never enabled by default. A passing historical backtest does not authorize live trading.

## 5. Security controls for every stage

- Least-privilege repository, dataset, notebook, and runtime access.
- MFA on GitHub, Kaggle, broker, and email accounts where available.
- No secrets in code, commits, notebook outputs, logs, screenshots, or strategy source.
- Use synthetic/sample data for external code review unless the reviewer genuinely needs the full archive.
- Review dependencies and third-party MQL5/Pine code before execution; keep MT5 DLL imports and WebRequest disabled unless specifically required and reviewed.
- Test on demo accounts first; verify symbol contract size, tick size/value, volume step, stop levels, filling mode, and trading hours for the actual broker.
- Keep a signed-off release record and preserve the prior known-good version for rollback.

## 6. Official platform references

- MetaTrader 5 distinguishes custom indicators (analysis only) from Expert Advisors (which can execute trades); MQL5/MetaEditor and Strategy Tester are the native development path.
- TradingView distinguishes Pine indicators (visuals/alerts) from Pine strategies (broker-emulator simulation and Strategy Tester). Alerts must be created by the user in the chart interface; code alone does not create a running alert.
- GitHub advises against committing credentials even in private repositories.
- Kaggle documents private datasets and private notebooks as separate visibility/sharing controls.

This roadmap is a project plan. It does not claim that any candidate setup has passed validation or that any indicator/EA/Pine implementation already exists.


## 7. Session and US equity-market-open effects (included in first research pass)

Treat time-of-day and market-session context as explanatory variables and candidate filters, not assumed trading edges.

- Label Asia, London, New York, London–New York overlap, broker daily maintenance/rollover, weekly open/close, and relevant holidays using UTC timestamps plus daylight-saving-aware session calendars.
- Explicitly label the US cash-equity core open at 09:30 America/New_York and close at 16:00 America/New_York, including early-close/holiday dates. Do not hard-code a fixed UTC offset.
- Measure XAUUSD behavior in event windows around the US equity open (for example, pre-open and post-open windows) and compare against matched non-open control windows on the same weekday/session/regime.
- Evaluate volatility, range, returns, direction, spread where available, slippage proxy, sweep/MSS frequency, follow-through, reversals, and cost-adjusted strategy expectancy.
- Separate the US equity cash open effect from COMEX futures activity, US macroeconomic releases, and London–New York overlap. Record overlapping events rather than attributing all movement to the stock-market open.
- Test whether session labels improve out-of-sample performance after multiple-testing correction. Do not assume the stock-market open is beneficial or that it should be a mandatory trade filter.
- Gold OTC is a near-continuous global market and liquidity varies through the day; published market descriptions commonly identify the Europe–US overlap as a high-liquidity period. These are hypotheses/context for testing, not guarantees for this broker's XAUUSD feed.

## 8. First pilot: one-year extraction and test

When the Freebuff workspace is available, first inspect the existing archive and downloader state. Select one contiguous year with the best available coverage (preferably a year already present locally or remotely). Do not automatically choose the latest year if it is incomplete.

1. Inventory existing files and manifests; compare expected and actual months, Bid/Ask sides, file sizes, row counts, date bounds, and hashes where already available.
2. Extract only missing months for the selected year. Do not overwrite or re-download verified existing months.
3. Preserve raw files unchanged; write a manifest and extraction/QC report with source, UTC coverage, row counts, gaps, duplicates, and integrity checks.
4. Build a small test dataset and run the PD-00 inventory, candle/line feature generation, and a minimal pattern-discovery smoke test.
5. Verify reproducibility and runtime; report all missing coverage and failures. This pilot tests the pipeline, not profitability.
6. Only after the pilot passes should the project request approval for broader historical extraction or larger compute.
