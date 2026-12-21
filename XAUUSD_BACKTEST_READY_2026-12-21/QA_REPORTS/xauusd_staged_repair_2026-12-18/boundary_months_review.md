# بازبینی پنج ماه دارای نقص صرفاً مرزی

- تاریخ: 2026-12-18T00:57:38Z
- ماه‌های مرزی (۵): `2011-12`, `2012-01`, `2012-04`, `2012-12`, `2013-12`
- ماه‌های زندهٔ ناقص غیرمرزی (۴۰): `2011-11`, `2013-05`, `2013-07`, `2013-08`, `2013-09`, `2014-08`, `2015-06`, `2015-09`, `2015-10`, `2016-06`, `2017-04`, `2017-05`, `2017-06`, `2017-07`, `2017-08`, `2017-09`, `2017-10`, `2017-11`, `2017-12`, `2018-01`, `2018-03`, `2018-04`, `2018-05`, `2018-06`, `2018-07`, `2018-08`, `2018-09`, `2018-10`, `2018-11`, `2019-03`, `2019-04`, `2019-05`, `2019-06`, `2019-07`, `2019-08`, `2020-02`, `2023-08`, `2024-03`, `2024-10`, `2024-12`
- مبنای بررسی: متن دقیق اطلاعیه‌های رسمی Dukascopy موجود در `source_audit/live_gap_21_notice_review.json` و overrideهای تاریخ‌دار.

| ماه | وضعیت قبل | کسری | بازهٔ مفقود | تصمیم | وضعیت بعد | ردیف افزوده |
|---|---|---:|---|---|---|---:|
| 2011-12 | INCOMPLETE | 60 | 2011-12-25T23:00:00Z..2011-12-26T00:00:00Z (60m, DOCUMENTED_CLOSURE_BOUNDARY_MISSING) | CORRECTED_WITH_OFFICIAL_DOC: status INCOMPLETE -> PASS | **PASS** | 0 |
| 2012-01 | INCOMPLETE | 53 | 2012-01-01T23:07:00Z..2012-01-02T00:00:00Z (53m, DOCUMENTED_CLOSURE_BOUNDARY_MISSING) | NOT_PROMOTED: official holiday extension introduces active-row conflict | **INCOMPLETE** | 0 |
| 2012-04 | INCOMPLETE | 2 | 2012-04-05T23:58:00Z..2012-04-06T00:00:00Z (2m, DOCUMENTED_CLOSURE_BOUNDARY_MISSING) | NOT_PROMOTED: archive conflict on official Good Friday closure | **INCOMPLETE** | 0 |
| 2012-12 | QUARANTINED | 60 | 2012-12-25T23:00:00Z..2012-12-26T00:00:00Z (60m, DOCUMENTED_CLOSURE_BOUNDARY_MISSING) | NOT_PROMOTED: missing after documented reopen + undocumented quarantine version | **QUARANTINED** | 0 |
| 2013-12 | INCOMPLETE | 60 | 2013-12-25T23:00:00Z..2013-12-26T00:00:00Z (60m, DOCUMENTED_CLOSURE_BOUNDARY_MISSING) | NOT_PROMOTED: missing after documented reopen | **INCOMPLETE** | 0 |

## 2011-12
- اطلاعیه: `dukascopy-xauusd-christmas-2011` | پنجرهٔ override: `2011-12-25T23:00:00Z` تا `2011-12-26T22:00:00Z`
- متن رسمی: Friday 23 December 2011: Normal Market Closure at 22:00 GMT; Sunday 25 December 2011: Normal Market Opening at 22:00 GMT; Friday 30 December 2011: Normal Market Closure at 22:00 GMT; Sunday 1st January 2012: Normal Market Opening at 22:00 GMT; Gold and Silver (XAU/USD and XAG/USD) will remain closed all day on Monday 26 December 2011 and Monday 2 January 2012.
- تصمیم: **CORRECTED_WITH_OFFICIAL_DOC: status INCOMPLETE -> PASS**
- دلیل: Dukascopy official 2011 notice says Gold/Silver remain closed all day Monday 26 December 2011. Official general hours (market opens Sunday 22:00 GMT winter; XAU/USD daily break 22:00-23:00 UTC) and JForex XAU/USD hours 18:00-17:00 America/New_York (winter 23:00-22:00 UTC) show the Monday trading session starts Sunday 25 December 23:00 UTC. The existing override started at 2011-12-26T00:00Z; correcting start to 2011-12-25T23:00Z covers the 60 missing expected-open minutes. Archive has no rows inside that closed hour and no active rows inside the closure; re-audit: expected 28,920 = observed 28,920, missing 0, structural errors 0. No raw row changed or added.

## 2012-01
- اطلاعیه: `dukascopy-xauusd-new-year-2012` | پنجرهٔ override: `2012-01-02T00:00:00Z` تا `2012-01-02T22:00:00Z`
- متن رسمی: Friday 23 December 2011: Normal Market Closure at 22:00 GMT; Sunday 25 December 2011: Normal Market Opening at 22:00 GMT; Friday 30 December 2011: Normal Market Closure at 22:00 GMT; Sunday 1st January 2012: Normal Market Opening at 22:00 GMT; Gold and Silver (XAU/USD and XAG/USD) will remain closed all day on Monday 26 December 2011 and Monday 2 January 2012.
- تصمیم: **NOT_PROMOTED: official holiday extension introduces active-row conflict**
- دلیل: Official notice closes Gold/Silver all day Monday 2 January 2012; extending closure to the Monday session start (Sunday 23:00 UTC) would cover the 53 missing minutes, but the raw archive contains 1 active non-flat row per side at 2012-01-01T23:06Z inside that closed session (plus flat-zero filler rows). Under the existing conservative window the 53 minutes are missing. Either reading leaves an unresolved calendar/feed conflict, so the month is not promoted.

## 2012-04
- اطلاعیه: `dukascopy-xauusd-good-friday-2012` | پنجرهٔ override: `2012-04-06T00:00:00Z` تا `2012-04-07T00:00:00Z`
- متن رسمی: Friday 6 April 2012: Regular Market Closing at 21:00 GMT; Sunday 8 April 2012: Regular Market Opening at 21:00 GMT; Gold and Silver (XAU/USD and XAG/USD) will remain closed all day on Friday 6 April 2012.
- تصمیم: **NOT_PROMOTED: archive conflict on official Good Friday closure**
- دلیل: Official 2012 Easter notice closes XAU/XAG all day Friday 6 April 2012. The existing override closes 2012-04-06T00:00Z..2012-04-07T00:00Z; the 2 missing minutes 2012-04-05T23:58-23:59Z are before that window. The raw archive also has 1,258 rows per side inside the official closure date with active prices (582 BID / 514 ASK non-flat from the existing override archive_conflict). The conflict is documented and unresolved; no promotion.

## 2012-12
- اطلاعیه: `dukascopy-xauusd-christmas-2012` | پنجرهٔ override: `2012-12-24T18:30:00Z` تا `2012-12-25T23:00:00Z`
- متن رسمی: Gold and Silver X-mas week: Monday 24 December - Trading stops at 18:30 GMT; Tuesday 25 December - Trading resumes at 23:00 GMT. New Years Eve: Monday 31 December - Trading stops at 22:00 GMT; Tuesday 1 January - Trading resumes at 23:00 GMT.
- تصمیم: **NOT_PROMOTED: missing after documented reopen + undocumented quarantine version**
- دلیل: Official 2012 holiday schedule says Gold/Silver resume at 23:00 GMT on 25 December. The missing 60 minutes (2012-12-25T23:00-23:59Z) are after the documented reopen, so they are genuine expected-open missing minutes. The quarantine copy adds 53 rows/side (23:06-23:59Z, with 23:44Z absent), leaving 7 of 60 minutes missing, and has no documented correction basis. Status stays QUARANTINED.

## 2013-12
- اطلاعیه: `dukascopy-xauusd-christmas-2013` | پنجرهٔ override: `2013-12-24T18:30:00Z` تا `2013-12-25T23:00:00Z`
- متن رسمی: Gold and Silver X-mas week: Tuesday 24 December - Trading stops at 18:30 GMT; Wednesday 25 December - Trading resumes at 23:00 GMT. New Years Eve: Tuesday 31 December - Trading stops at 22:00 GMT; Wednesday 1 January - Trading resumes at 23:00 GMT.
- تصمیم: **NOT_PROMOTED: missing after documented reopen**
- دلیل: Official 2013 holiday schedule says Gold/Silver resume at 23:00 GMT on 25 December. The missing 60 minutes (2013-12-25T23:00-23:59Z) are after the documented reopen; the archive's next row is 2013-12-26T00:00Z. No alternative version adds rows. Status stays INCOMPLETE.

