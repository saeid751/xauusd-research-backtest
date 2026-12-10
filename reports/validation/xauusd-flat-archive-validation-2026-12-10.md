# XAUUSD flat-archive code validation — 2026-12-10

## Tested source snapshot

- Repository: `saeid751/xauusd-research-backtest`
- Branch: `research/combined-10y-21m-backtest-2026-12-10`
- Branch head at report creation: `958da13abd83777f5b0ede3244f0416cf387bcaa`
- PR: [#20](https://github.com/saeid751/xauusd-research-backtest/pull/20) (Draft; not merged)
- Default branch `main` remained unchanged at `e7001eb75fdbaa528ab8be14cdc34e6c14c269f5`.
- The 19 Python source/test files copied into Deepnote were byte-for-byte compared with the same GitHub branch paths before testing.

## Execution evidence

- Environment: Deepnote Basic machine, Linux x86_64, Python 3.13.18.
- Compile check: `python -m compileall -q market_sessions.py scripts tests` — PASS (exit 0).
- Unit tests: `python -m unittest discover -s tests -p 'test_*.py' -v` — PASS.
- Result: **81 tests passed**, 0 failures, 0 errors; 24.523 seconds.
- Deepnote run ID: `677f66f2-e834-4364-a0f0-83db9022f51e`.
- Test run window: 2026-12-10 15:05:17.931–15:05:52.218 UTC.
- A separate read-only hash run completed successfully: `ec28c073-a102-4dea-8a4c-df87abce04d7`.

The test set covers:
- 120-month and 21-month exact calendar coverage gates;
- flat 141-bundle filename classification and temporary symlink selection;
- strict Bid/Ask timestamp and OHLCV overlap comparisons;
- DST-aware session filtering before strategy calculations;
- official holiday/provider closure classification and exact close-boundary minutes;
- preservation of raw closure prints while excluding them from research inputs;
- fail-closed monthly QC for undocumented out-of-session prints;
- force-download behavior without changing the default no-redownload behavior;
- byte-identical quarantine restoration and refusal to overwrite different existing raw files.

## SHA-256 fingerprints of tested source files

| File | SHA-256 |
|---|---|
| `market_sessions.py` | `12eab242a3adb1926c8e785cb1fc5024d9f8a0df9cc2a1173795aef4e22e2611` |
| `scripts/download_xauusd.py` | `a21d613ad9fc6dbe8b956a2fcb60fcd88e56ef07a0c187b9a65762e0f3fdb56d` |
| `scripts/package_xauusd_month.py` | `ca3157c588334a03435faa78c0775995a6318808363a00f323321c781c86a047` |
| `scripts/restore_xauusd_quarantine.py` | `66375326863f2ef7747b50f6fba393e7cb7d583cfeb5ab9b6ec0f283e981b202` |
| `scripts/audit_xauusd_flat_archive.py` | `5a4d4bbbdfbd544a795d58eb505ce601ff1656bf9180a2a4d0ff83b058d80f0a` |
| `scripts/backtest_xauusd_range.py` | `2cdaec03b305cfcdd585fe51470922048b1c74825ae81610b67264e34bef9ce8` |
| `scripts/backtest_xauusd_archive_union.py` | `f5edf5da775fe64c7a24718c44289c6380d7d65c6146820e344d6d72bb382a0a` |
| `scripts/backtest_xauusd_ema_baseline.py` | `f0c25dfab6f8305d9c5930e0d838ce0aaa47a0b9414ea13b4d1172e3e529791d` |
| `data/calendar/dukascopy_xauusd_breaks_2016-12_2026-11.json` | `49500fb18d562171c397e7bc9e3fbdc9f20902d00762a01f49457c89127c44ee` |
| `data/calendar/xauusd_documented_overrides.json` | `50478f06ea5ca5d5a872e713fe0827f82bfe472a8ac3e2fd494fce2bfa8cf7bc` |

## Data recovery status — not yet complete

The code changes are tested, but the approved eight-month recovery has **not** executed:

- Existing quarantine data for 2018-02, 2019-03, 2019-07, 2019-09 and 2019-11 have not yet been restored into the archive.
- 2019-03 still has a documented 60-minute expected-session gap in the current quarantine source; the workflow is configured to preserve the old bytes and force a scoped re-fetch of that month.
- 2024-07 and 2024-10 are configured for month-only downloads.
- The verified November 2026 v2 Release is configured for re-verification; a separate recovery_21m bundle is to be repackaged from those same verified raw bytes, without a new download.
- No raw archive file was changed, deleted, or downloaded by the Deepnote test run.
- No Kaggle dataset version was created or modified.
- No GitHub Release was published by the failed Actions attempt.

## GitHub Actions execution blocker

The scoped recovery workflow was added to the existing monthly-extraction workflow and triggered on this branch only. Run [48574136103](https://github.com/saeid751/xauusd-research-backtest/actions/runs/48574136103) created all eight month jobs, but each job failed before executing any step; the connector returned empty step lists and no downloadable logs/artifacts. The separate unit-test Actions run also failed before steps. A failed-job rerun did not change this.

The exact GitHub-side runner/startup cause is **unverified**. Do not interpret these failed runs as a data or Python test failure: the same current source and 81 tests passed in Deepnote. Once GitHub Actions can start jobs again, rerun the scoped recovery workflow; it does not touch `main` or merge PR #20.
