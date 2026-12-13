# XAUUSD pipeline test results

Generated (UTC): 2026-12-13

Branch: `data/xauusd-full-m1-audit-timeframes-2026-12-13` (local commits only; no push, no merge).

## 1. Unit tests

Command:

```bash
python3 -m pytest tests/test_xauusd_full_pipeline.py -q
```

Result: **PASS** — `8 passed, 13 warnings in 0.48s`.

## 2. December 2026 gap fetch

Commands:

```bash
python3 scripts/fetch_xauusd_dec2026_gap.py
python3 scripts/retry_dec2026_last_hours.py
python3 scripts/merge_dec2026_fetch_evidence.py
```

Result: **PASS with a recorded PARTIAL month.**

- Attempts recorded: 280 (HTTP 200: 72, HTTP 503: 52, connection errors/timeouts: 156).
- Hours that returned tick data: 26.
- Calibration against stored M1 before the append: PASS on both sides,
  open/high/low/close difference 0.0 on 16 minutes, volume difference below 2e-9.
- Candles appended: BID 1,514, ASK 1,513 (window 2026-12-10T19:46Z .. 2026-12-11T21:59Z).
- 2026-12-11 22:00Z returned HTTP 200 with an empty body (market closed).
- No candle was invented or backfilled. The raw archive was not written.

## 3. Timeframe rebuild (December 2026 only)

Command:

```bash
python3 scripts/build_xauusd_full_timeframes.py --months 2026-12 --skip-staging
```

Result: **PASS_WITH_INCOMPLETE_BARS** — 3,976 files, 0 errors,
4,841,013 complete bars, 6,957 incomplete session bars.
Partial months: 2003-05 and 2026-12.

## 4. Independent re-derivation validator

Command:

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

BID and ASK bar counts are equal in every timeframe:
M5 2,075,957; M15 692,039; H1 173,028; H4 44,065; D1 7,351; W1 1,232; MN1 284.

## 5. M1 audit

Commands:

```bash
python3 scripts/audit_xauusd_full_m1.py --source-dir data/output/xauusd_all --report-name xauusd_m1_full_audit_raw
python3 scripts/audit_xauusd_full_m1.py --source-dir data/corrected/xauusd_m1 --report-name xauusd_m1_full_audit
```

Result: **PASS with recorded residuals.**

- Corrected M1: BID 10,378,744 rows, ASK 10,378,748 rows, last candle 2026-12-11T21:59Z.
- 0 duplicate timestamps, 0 OHLC violations, 0 unexplained gaps, 0 negative spreads.
- 283 of 284 months have identical BID/ASK timestamp sets; 4 ASK-only minutes in 2026-12 remain.
- Raw archive: 10,377,230 rows per side, unchanged, last candle 2026-12-10T19:45Z.

## 6. Labels

| Item | Label | Reason |
|---|---|---|
| December 2026 M1 | PARTIAL | month not over; last provider candle 2026-12-11T21:59Z |
| December 2026 M5..MN1 | PARTIAL | derived from a PARTIAL month |
| Other 283 months | PASS | audit and validator show 0 errors |
| Timeframe build | PASS_WITH_INCOMPLETE_BARS | 6,957 single-tick session bars are documented, not filled |
| Validator | PASS | 0 issues over 3,976 files |
