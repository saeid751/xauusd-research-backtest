# XAUUSD pipeline test results

Generated (UTC): 2026-12-13

Branch: `data/xauusd-full-m1-audit-timeframes-2026-12-13` (local commits only; no push, no merge).

## 1. Unit tests

```bash
python3 -m pytest tests/test_xauusd_full_pipeline.py -q
```

Result: **PASS** — `8 passed, 13 warnings in 0.41s`.

## 2. Gap classification against the provider

```bash
python3 scripts/probe_xauusd_edge_hours.py        # 26 targeted hours
python3 scripts/classify_xauusd_gaps.py
```

Result: **PASS** — every gap run classified, 0 unresolved.

| Side | gap runs | calendar closure | session start | no data at source | unresolved |
|---|---:|---:|---:|---:|---:|
| BID | 1,634 | 1,016 | 228 | 390 | 0 |
| ASK | 1,634 | 1,016 | 228 | 390 | 0 |

Provider hours downloaded as evidence: 126. Of those, 90 checked hours of
2003-2009 contain no tick after 23:58, and 27 hours returned an empty body.

## 3. Candles filled from the provider

| Month | Side | Candles | Reason |
|---|---|---:|---|
| 2012-12 | BID / ASK | 53 / 53 | 2012-12-25 23:59Z print existed at the source |
| 2019-03 | BID / ASK | 60 / 60 | 2019-03-10 23:00-23:59Z hour was skipped by the extraction |
| 2026-12 | BID | 5 | 2026-12-03/06/07/08/09 23:59Z |
| 2026-12 | ASK | 1 | 2026-12-08 23:59Z |

BID/ASK parity after the fills: 284 of 284 months have identical timestamp
sets; 0 bid-only, 0 ask-only, 0 rows with ask < bid.

## 4. Rebuild of affected timeframes

```bash
python3 scripts/build_xauusd_full_timeframes.py --months <window> --skip-staging
python3 scripts/rebuild_w1_all.py
```

Result: **PASS_WITH_INCOMPLETE_BARS** — 3,976 files, 0 errors,
4,841,106 complete bars, 6,934 incomplete session bars, 568 W1 partitions
with 2,464 weekly bars.

The W1 rebuild was needed because a month-limited build wrote a boundary week
into the previous month's file. All W1 partitions are now stitched from the
full M1 series in one pass.

## 5. Independent re-derivation validator

```bash
python3 scripts/validate_xauusd_full_timeframes.py
```

Result: **PASS** — 0 issues.

| Control | Checked | Failed |
|---|---:|---:|
| ohlcv_matches_m1 | 3410 | 0 |
| row_count_matches_m1 | 3408 | 0 |
| monotonic_unique_index | 3408 | 0 |
| utc_boundary_alignment | 2842 | 0 |
| month_partition_coverage | 3976 | 0 |

## 6. M1 audit after the fills

```bash
python3 scripts/audit_xauusd_full_m1.py --source-dir data/corrected/xauusd_m1 --report-name xauusd_m1_full_audit
python3 scripts/audit_xauusd_full_m1.py --source-dir data/output/xauusd_all --report-name xauusd_m1_full_audit_raw
```

Result: **PASS with recorded residuals.**

- Corrected M1: BID 10,378,862 rows, ASK 10,378,862 rows, last candle 2026-12-11T21:59Z.
- 0 duplicate timestamps, 0 OHLC violations, 0 unexplained gaps, 0 negative spreads.
- 384 gap runs still hold expected-open minutes. All are classified: 383 have no
  tick at the source, 1 is a provider session start (2015-06-30 22:00Z).
- Raw archive: 10,377,230 rows per side, unchanged, last candle 2026-12-10T19:45Z.

## 7. Labels

| Item | Label | Reason |
|---|---|---|
| December 2026 M1 | PARTIAL | month not over; last provider candle 2026-12-11T21:59Z |
| December 2026 M5..MN1 | PARTIAL | derived from a PARTIAL month |
| Other 283 months | PASS | audit and validator show 0 errors |
| Timeframe build | PASS_WITH_INCOMPLETE_BARS | 6,934 single-tick session bars are documented, not filled |
| Validator | PASS | 0 issues over 3,976 files |
| Gap classification | PASS | 3,268 runs classified, 0 unresolved defects |
