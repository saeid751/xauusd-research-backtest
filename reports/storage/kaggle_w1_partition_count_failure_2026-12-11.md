# Kaggle W1 monthly-partition count failure — 2026-12-11

## Evidence

The private Kaggle kernel `kbpl751/xauusd-10y-21m-flat-archive-backtest-ready` completed its source preflight and monthly timeframe build, then failed in the compact-output stage at the W1 BID partition-count assertion:

```
RuntimeError: W1 BID: expected 120 monthly files, got 121
```

The failed run's output inventory contained the M5, M15, H1, H4 and D1 combined BID/ASK files. W1 and MN1 compaction had not completed. This is a deterministic validation-code defect, not evidence of corrupt M1 source data.

## Root cause

W1 bars are Monday-anchored (`W-MON`) and are grouped into output files by the calendar month of the weekly bar's Monday timestamp. The 120-month source window is 2016-12 through 2026-11, but its first partial weekly bar begins on Monday 2016-11-28 and contains the first source minutes from December 2016. It therefore creates one additional W1 partition labelled 2016-11.

The expected W1 partition labels are exactly 2016-11 through 2026-11 inclusive (121 labels). This does not add a source M1 month and does not change the 120-month research window. The leading partial weekly bar remains subject to `is_complete` and must not enter signals if incomplete.

## Correction prepared

The Kaggle notebook's compaction assertion was corrected to:
- expect 121 monthly partitions for W1 only;
- expect 120 partitions for M5, M15, H1, H4, D1 and MN1;
- verify the W1 partition labels are exactly 2016-11..2026-11 before concatenation;
- retain the existing duplicate-index and monotonic-index checks after concatenation.

The corrected notebook source was read back from the Deepnote workspace and the patch was confirmed present.

## Execution status at report time

- Source M1 preflight: PASS; 240 10Y BID/ASK files reconciled against GitHub and Kaggle manifests, 4,388,999 aligned rows per side.
- Previous Kaggle build: failed only at the W1 partition-count assertion.
- Corrected Kaggle notebook submission: not yet verified. The first SaveKernel attempt returned HTTP 409 because the existing notebook title was already in use; the existing kernel slug was then set explicitly, but the subsequent Deepnote execution request was rate-limited.
- No raw M1 files were changed, re-downloaded, or republished. No paid compute was requested. No `main` changes or merges were made.

## Acceptance gate

Do not mark the 10Y/21M archive BACKTEST_READY until the corrected private CPU-only Kaggle run completes, all 14 flat BID/ASK timeframe outputs (M5/M15/H1/H4/D1/W1/MN1) are present and read-back/hash verified, and both 10Y and 21M baseline reports plus trade ledgers are persisted. Preserve the 195 expected-open 10Y M1 gaps as explicit exclusions; 21M must retain zero expected-open M1 gaps.


## Latest session-cap check — 2026-12-11

A fresh read-only Kaggle session-status query from the connected Deepnote workspace returned:
- `xauusd-10y-21m-flat-archive-backtest-ready`: `RUNNING`.
- `xauusd-full-history-research`: `COMPLETE`.

A subsequent `QUICK_SAVE` attempt against the existing 10Y/21M kernel also returned HTTP 200 with the API-level error `Maximum batch CPU session count of 1 reached.` (no new version number). A fresh status/output check still reports `RUNNING` with empty logs and no output files. Thus the 10Y/21M kernel is occupying Kaggle's single available batch CPU session without producing progress; a second build cannot be started until that session releases or is canceled. The earlier run output includes the W1 assertion traceback, but the latest status endpoint still reports RUNNING. Do not start duplicate sessions or stop it without first confirming its current output/status. The corrected notebook source remains saved in the Deepnote execution block; a new Kaggle version has not been confirmed.
