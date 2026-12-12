# Flat XAUUSD archive audit

The monthly archive is stored flat in one directory. The filenames are classified as follows:

- `xauusd-YYYY-MM.tar.gz`: ten-year source for a non-overlap month.
- `xauusd-YYYY-MM-ten_year.tar.gz`: ten-year source for an overlap month.
- `xauusd-YYYY-MM-recovery_21m.tar.gz`: recovered 21-month source for an overlap month.

Run the strict read-only audit before any combined backtest:

```bash
python scripts/audit_xauusd_flat_archive.py \
  --archive-dir data/archive/xauusd/monthly \
  --output reports/data_quality/xauusd_flat_archive_audit.json
```

The audit verifies every bundle using the existing monthly verifier, requires exactly 120 ten-year months (2016-12 through 2026-11) and 21 recovery months (2025-03 through 2026-11), and compares Bid and Ask timestamp + OHLCV content for every shared month. It returns exit code 2 and `backtest_allowed=false` if any expected month is missing, any bundle fails QC, any unexpected archive file exists, or any overlap differs.

**Important:** this audit does not download, repair, move, overwrite, or delete archive files. It does not run a strategy backtest. A PASS is a prerequisite, not a profitability result.

After the audit passes, run the three backtests directly from the same flat folder:

```bash
python scripts/backtest_xauusd_archive_union.py \
  --flat-source-dir data/archive/xauusd/monthly \
  --output-dir reports/backtests
```

The runner requires exactly 141 source bundles (120 ten-year + 21 recovery). It builds temporary symlink-only views, compares all 21 overlap months at raw Bid/Ask timestamp + OHLCV level, selects one source bundle per unique calendar month, and deletes only its temporary symlinks after the run. It does not create subfolders or additional bundle copies in the user's archive directory. Out-of-session raw rows remain unchanged in the source bundles but are filtered from strategy indicators and execution.

## Current known blockers from the 2026-12-10 archive inventory

The reported inventory contained only 112/120 ten-year bundles and 20/21 recovery bundles. Missing ten-year months were 2018-02, 2019-03, 2019-07, 2019-09, 2019-11, and 2024-10, plus the two QC-failed slots 2024-07 and 2026-11. The recovery source also had a QC-failed 2026-11 bundle. These are blockers until the exact files are re-audited and corrected.

Existing reports that say `status=COMPLETED` while declaring only 112 canonical months must not be interpreted as a complete 120-month backtest. The 21-month report with only 20 months is likewise not a complete 21-month result. Do not compare or promote these as full-range results.

No data download or replacement is authorized by this audit. Preserve all existing files and use a separate recovery workflow for any missing or invalid month.
