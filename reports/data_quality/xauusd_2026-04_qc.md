# XAUUSD 2026-04 — QC report (PASS)

- Month: 2026-04 only. Window UTC `[2026-04-01T00:00:00Z, 2026-05-01T00:00:00Z)`.
- Task: Issue #1 comments `7538109531`, `7538243274`, `7538487015`.
- Extraction: not repeated. The existing local April Bid/Ask raw files were reused.
- Calendar change: limited Good Friday rule in `market_sessions.py` (see below).
- Result: **all tests and all QC gates PASS**. Data published on branch `fix/good-friday-xauusd-calendar-april-2026` only.

## Files checked

| side | rows | bytes | first UTC | last UTC | SHA-256 |
|---|---|---|---|---|---|
| Bid | 35,279 | 2,004,711 | 2026-04-01T00:00:00Z | 2026-04-30T23:59:00Z | `d825baf176d5d1fe547e076a1c07e093031d15bc953a63d979c19eca66f710b9` |
| Ask | 35,279 | 2,004,608 | 2026-04-01T00:00:00Z | 2026-04-30T23:59:00Z | `a216519074c2fcd6cb3663ec1adea8031ca2482e8b75f980dcf29065b90795e9` |

The raw SHA-256 values were recorded before the work and after the work. They are identical.
The Bid SHA-256 also equals `raw_m1_sha256` for 2026-04 in `data/xauusd/manifest.csv`.

## Calendar fix and its exact scope

Dukascopy XAU/USD closes for the whole Good Friday. Trading stops on Thursday at
17:00 `America/New_York` and resumes on Sunday at 18:00 `America/New_York`.
The rule is computed from Gregorian Easter Sunday (`easter_sunday`, `good_friday`).
It is not inferred from the US federal holiday calendar, which does not contain Good Friday.

For 2026: Easter Sunday = 2026-04-05, Good Friday = 2026-04-03.
Closure window = `2026-04-02T21:00:00Z` .. `2026-04-05T22:00:00Z`.

Scope of the change: only that Thursday evening, Good Friday itself and the following
weekend gap. The Thursday daytime session and every other Friday keep the normal schedule.
Expected open minutes for April 2026 drop by exactly 1,380: 30,360 -> 28,980.
No threshold, downloader, extraction command or raw file was changed.

## Tests (real output)

```
$ .venv/bin/python -m unittest tests.test_market_sessions
Ran 19 tests in 0.145s
OK

$ .venv/bin/python -m unittest discover -s tests -p "test_*.py"
Ran 60 tests in 8.252s
OK
```

New/updated calendar tests:
- `test_good_friday_2026_closure_is_expected` — the real April gap classifies as `good_friday`.
- `test_good_friday_is_not_derived_from_the_federal_holiday_calendar` — asserts Easter/Good Friday 2026 dates and that 2026-04-03 is not in the federal list; 2025 case too.
- `test_good_friday_has_no_expected_session_minutes` — 2024-03-29, 2025-04-18, 2026-04-03, 2027-03-26.
- `test_thursday_before_good_friday_closes_at_17_new_york` — Thursday daytime open, evening closed.
- `test_days_around_good_friday_keep_their_normal_schedule` — Saturday closed, Sunday reopens 22:00Z, regular Friday 2026-04-10 keeps 1,260 expected minutes and its gap is `weekend`.
- `test_april_2026_expected_minutes_drop_by_exactly_1380` — April 2026 total is 28,980.

## QC gates (unchanged policy)

| gate | threshold | result |
|---|---|---|
| files exist and are non-empty | — | PASS |
| row floor | >= 10,000 | PASS (35,279) |
| timestamps ordered, unique, inside `[2026-04-01, 2026-05-01)` | — | PASS (duplicates 0, bad OHLC 0) |
| OHLC numeric, finite, positive, valid geometry | — | PASS |
| out-of-session rows are flat with zero volume | all rows | PASS (6,300 of 6,300) |
| expected-session coverage | >= 99.5% | PASS (99.9965%, 28,979 / 28,980) |
| longest missing expected-session run | <= 10 min | PASS (1 min) |
| Bid/Ask timestamp overlap | >= 99.99% | PASS (100.0000%, 35,279 common) |
| no negative Ask-minus-Bid close spread | 0 rows | PASS (0 rows) |
| archive round-trip verify | — | PASS (`VERIFIED_AND_RESTORED`) |

Bid/Ask spread (close): min 0.080, median 0.727, mean 1.011, max 7.014.

## Gaps in the month

| from | to | missing minutes | classification |
|---|---|---|---|
| 2026-04-02T20:58Z | 2026-04-05T00:00Z | 3,061 | `good_friday` |
| 2026-04-10T20:59Z | 2026-04-12T00:00Z | 1,620 | `weekend` |
| 2026-04-17T20:59Z | 2026-04-19T00:00Z | 1,620 | `weekend` |
| 2026-04-24T20:59Z | 2026-04-26T00:00Z | 1,620 | `weekend` |

Gap audit: 4 missing runs, 4 expected closures, 0 unclassified, 0 over threshold.
One expected-session minute is absent at `2026-04-02T20:59Z`, the last minute before the
Thursday 17:00 New York close on the Good Friday week. It is a 1-minute feed hole, far
inside the 10-minute limit, and it is reported, not filled.

## Archive proof

Bundle built by `scripts/package_xauusd_month.py --month 2026-04`:
978,245 bytes, SHA-256 `917ae2e2cd502c00debb7898fc12611851b49e2278aab3e19fa25f065a8646e2`.
`--verify-archive` returned `VERIFIED_AND_RESTORED` and restored files with the same
SHA-256 as the local raw files.

## Why raw CSVs are in the Git branch

`docs/DATA_POLICY.md` normally stores raw CSVs in GitHub Releases. Issue #1 comments
`7538487015` and this cycle's instruction explicitly require the Bid/Ask CSVs, manifest,
QC report and SHA256SUMS in a separate Git branch instead. The explicit instruction wins
for this cycle. They are on the separate branch only, not on `main`, and no Release or PR
was created.
