# Cross-market extraction and data-readiness contract

**Applies to:** XAUUSD, Iran equities, cryptocurrencies, and later Dow Jones, Nasdaq, and EUR/USD.
**Current phase:** data acquisition, source validation, raw-data QA, storage verification, and backtest-readiness only. Strategy discovery/backtesting is a separate phase and must not run under this contract.

## 1. Independent projects, shared standards
Keep separate project roots, manifests, source adapters, schemas, calendars, QA reports, and storage destinations for:
- XAUUSD / global gold;
- Iran equities / TSETMC;
- crypto Spot, USD-M Futures, and (only after schema-specific implementation) COIN-M;
- later: Dow Jones, Nasdaq, and EUR/USD.

Share only generic, tested infrastructure. Never reuse an instrument's trading calendar, contract semantics, timestamp units, volume meaning, or symbol mapping for another market without independent evidence.

## 2. Instrument inventory before extraction
For every instrument, record:
- provider and venue; instrument identifier; market type (spot, CFD, future, perpetual, equity);
- quote/base currency, contract multiplier, tick size, price precision, volume unit;
- listing date, delisting/expiry date, symbol changes and successor mappings;
- available intervals, first/last available timestamps, archive file cadence;
- session timezone, DST rules, holidays, maintenance breaks, early closes.

Current exchange symbol lists are not a historical universe. Delisted instruments require historical archive inventory and dated listing/delisting evidence. Mark undocumented listings as provisional, not complete.

## 3. Source preflight and cost control
Before bulk acquisition:
1. Test a small representative sample across early/current periods and each market type.
2. Check official archive paths, status, Content-Length, checksum sidecars, schema, timestamp units, and update cadence.
3. Estimate expected file count and total bytes using the actual instrument/month inventory.
4. Decide monthly vs daily acquisition: monthly archives for historical bulk where available; daily archives for recent incremental updates; reconcile overlaps and archive corrections.
5. Obtain explicit approval before bulk downloads, paid services, large storage allocations, or irreversible publication.

A successful HTTP response or HEAD request is not proof that a file parses or that a historical range is complete.

## 4. Immutable raw acquisition
- Raw source files are immutable. Never overwrite an existing raw file.
- Download to a unique staging file; enforce size/time bounds; verify source checksum and local SHA-256; verify ZIP CRC and schema.
- Publish with no-clobber semantics only after integrity checks pass.
- Preserve incomplete/conflicting staging files for diagnosis; never silently replace them.
- Make retries idempotent and resume only when byte count and hash match the expected source.
- Record every source response, failure, retry, and no-data result.

## 5. Manifest contract
One manifest record per source file must include:
- source/provider URL, market, instrument, interval, archive period and UTC coverage;
- source checksum, local SHA-256, byte count, ZIP/CSV member names;
- row count, first/last timestamps, timestamp unit, schema version;
- extraction timestamp, script version, Git commit SHA, runtime versions;
- validation results, status (PASS / NO_DATA / FAIL / CONFLICT), retry history.

A monthly file count or raw byte count is not a completeness metric by itself.

## 6. Schema and timestamp validation
- Use explicit per-market schemas. Binance Spot, USD-M, and COIN-M are not interchangeable; Dukascopy Bid and Ask remain separate; TSETMC has its own daily market schema.
- Reject missing/non-numeric/non-finite values, invalid OHLC geometry, negative volumes, non-integer timestamps/trade counts, duplicates, and non-monotonic ordering.
- Validate timestamp unit explicitly (seconds/milliseconds/microseconds); never infer it from magnitude alone without a documented boundary rule.
- Enforce exact interval alignment and close-time semantics where the source defines them.
- Keep all canonical timestamps in UTC. Apply local session time only inside instrument-specific calendar logic.

## 7. Calendar and gap audit — separate from file integrity
File-level PASS does not imply market-calendar completeness.
- Build a versioned session calendar per instrument and provider, including DST, holidays, maintenance, early closes, and dated provider notices.
- Classify each gap as documented closure, provider break, proven no-tick/no-trade, extraction gap, feed outage, or unresolved.
- A missing candle is not automatically a market closure. A zero-tick interval is not automatically a valid no-trade interval without source evidence.
- Never forward-fill, fabricate, or silently drop missing bars.
- Keep raw observations that conflict with an official closure; record the conflict and apply a documented derived-data exclusion rather than altering raw history.
- Any calendar override must have a source, exact UTC interval, rationale, and regression test.

## 8. Independent verification and readiness gates
A dataset is not READY until all applicable gates pass:
1. source inventory coverage and historical instrument mapping;
2. file integrity, checksum, schema, row, timestamp, duplicate, OHLC and volume checks;
3. expected-session coverage and documented gap/conflict reconciliation;
4. independent-source or tick-to-bar cross-check for critical gaps and sample periods;
5. independent fresh-process read-back from the approved storage destination with hashes matched to the manifest;
6. code regression tests, CI evidence, and a reproducible report tied to the exact Git commit.

Use distinct states:
- `PILOT_PASS`: only the sample method is proven;
- `RAW_QA_PASS`: files pass structural/integrity checks;
- `CALENDAR_QA_PASS`: expected sessions and gaps are reconciled;
- `STORAGE_READBACK_PASS`: destination contents match the manifest;
- `BACKTEST_READY`: all required gates pass for the exact research window.

Do not collapse these into one generic PASS.

## 9. Derived timeframes
Build M5/M15/H1/H4/D1/W1 only from a certified base timeframe, using explicit UTC boundaries and market calendars. Test month/year/week boundaries, DST transitions, partial sessions, duplicate handling, and aggregation consistency. Never build final timeframes from an incomplete or unverified raw archive.

## 10. Cross-market transfer lessons
- XAUUSD: a minute timestamp with non-zero seconds must fail M1 validation. A calendar gate is separate from the downloader's file-level strict flag. Dukascopy session logic is not a universal FX/index calendar.
- Crypto: Spot timestamps changed from milliseconds to microseconds at the 2025-01-01 boundary in Binance Spot archives; Futures remain a separate schema. COIN-M must not be parsed using the USD-M schema. Enforce exact close_time and finite numeric fields.
- Iran equities: use exchange trading dates, holidays, price adjustments, symbol changes, and delisted instruments; do not apply 24/7 crypto assumptions.
- Dow Jones/Nasdaq: confirm the actual provider instrument (CFD vs futures vs index), contract specifications, session, holidays, and historical symbol availability before downloading.
- EUR/USD: confirm provider feed and Bid/Ask semantics, DST/session rules, and whether the source is spot FX or a broker CFD.

## 11. Storage and version control
- GitHub stores source code, tests, configuration, instrument inventories, manifests, small QA reports, and documentation.
- Large raw/derived datasets go only to a separately approved data store with verified read-back.
- Every successful method records commit SHA, script hash, runtime versions, test results, and limitations.
- Work on branches. Do not merge to `main` without explicit approval.
- Never delete or overwrite raw data without explicit approval.

## 12. Phase boundary
Until the user separately authorizes research:
- do not run setup discovery, strategy optimization, parameter search, or backtests;
- do not convert data QA findings into claims about strategy profitability;
- report only extraction coverage, integrity, storage, and readiness.
