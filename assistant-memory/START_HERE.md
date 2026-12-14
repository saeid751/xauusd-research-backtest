# Start Here — Recovery Checklist

Read this file before any task when prior context may be missing.

## 1. Global rules
- Canonical global protocol: `docs/ASSISTANT_GLOBAL_WORK_PROTOCOL_FA.md` on `docs/assistant-global-work-protocol`.
- Re-read the protocol at the start and before stopping.
- Verify current state with live tools; never treat this memory as a substitute for checking current files, branches, CI, scheduled jobs, data, or sources.
- Never use `main` as a write target without explicit user approval. Work on a dedicated branch and do not merge without approval.
- No costly/large downloads, paid upgrades, purchases, destructive changes, or raw-data overwrites without explicit approval.
- Do not repeat downloads, tests, or investigations already completed unless new evidence justifies it.

## 2. Read in this order
1. `README.md`
2. `CURRENT_STATE.md`
3. `DECISIONS.md`
4. Latest file in `daily/`
5. Relevant project documentation linked from `CURRENT_STATE.md`

## 3. Market and research priorities
1. XAUUSD / global gold research and daily market monitoring.
2. Iran market: finish the stock-universe/data acquisition and quality pipeline; then research setups.
3. Crypto: start data/source feasibility and research after the Iran stock-market pipeline is operational.
4. Keep daily market-opportunity analysis separate from empirical setup-profitability research.

## 4. Required daily report structure
### Part I — Market and same-day opportunities
- XAUUSD
- Iran market (indices, sectors, stocks/funds, gold/coin where relevant)
- Crypto (BTC/ETH and liquid candidates)
For each: source/time, facts, technical/fundamental analysis, conditional setup, entry/SL/targets/R:R only when supported, invalidation, or explicit NO TRADE.

### Part II — Profitable-setup research project status
Separate XAUUSD, Iran equities, and crypto:
- hypotheses and exact rules tested;
- work/code/data completed;
- reproducible results and OOS/robustness metrics;
- negative results and failures;
- current blockers and next executable action.
Never label a setup profitable without reproducible cost-aware out-of-sample evidence.

## 5. Evidence and status labels
Use `VERIFIED`, `REPORTED_NOT_INDEPENDENTLY_VERIFIED`, `HYPOTHESIS`, `BLOCKED`, `NOT_STARTED`, or `UNKNOWN`.
Record UTC timestamps and source links where practical. Preserve hashes and commit SHAs for code/data artifacts.
