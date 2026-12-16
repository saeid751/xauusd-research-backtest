# Iran market daily archive and backtest-data pipeline

This branch versions the Iran/TSETMC daily market archive pipeline and its QA gates. It does **not** contain the raw market archive; raw files remain in the private Deepnote project until a separate, approved remote-storage transfer is configured.

## Pipeline

- `tsetmc_market_archive.py` — daily market-wide retrieval, immutable raw writes, append-only manifest, row/schema QA, and instrument-master utilities.
- `tsetmc_parallel_runner.py` — bounded/resumable extraction runner.
- `tsetmc_archive_integrity_audit.py` — independent gzip/JSON/schema/date/path/hash read-back audit. Resume skips only when the latest audit record matches the current manifest artifact identity.
- `tsetmc_archive_reconcile.py` — manifest/raw inventory reconciliation.
- `tsetmc_market_calendar.py` — TSE/IFB index-calendar cross-check. It distinguishes actual index movement from unchanged carry-forward rows; index-row presence alone is not treated as proof of a trading session.
- `tsetmc_corporate_action_check.py` — corporate-action and adjustment-factor validation.
- `tsetmc_build_backtest_ready.py` — creates a survivorship-aware, corporate-action-adjusted daily equity dataset only after all hard QA gates pass.
- `tsetmc_index_code_probe.py` — read-only alternate-index-code feasibility probe.
- `tests/test_tsetmc_market_archive.py` — regression suite.

## QA commands

```bash
python -m py_compile tsetmc_market_archive.py tsetmc_parallel_runner.py tsetmc_archive_integrity_audit.py tsetmc_archive_reconcile.py tsetmc_market_calendar.py tsetmc_corporate_action_check.py tsetmc_build_backtest_ready.py tsetmc_index_code_probe.py
python -m unittest discover -s tests -p test_tsetmc_market_archive.py -v
```

## Storage policy

- Raw daily JSON.GZ files are immutable and are never overwritten.
- Manifests and audit logs are append-only.
- Failed, empty, and recovery attempts remain distinguishable; no missing candle/day is synthesized.
- Raw data is not committed to this GitHub branch. A dedicated `IRAN_KAGGLE` integration is required before a Kaggle transfer; the separate `CRYPTO_KAGGLE` integration must not be reused for Iran.
- Do not merge this branch to `main` without explicit approval.

## Current gate (2026-12-16)

- 7,498 candidate dates are terminal: 5,761 PASS and 1,737 NO_DATA.
- 7,498 raw files (266,665,627 compressed bytes) are present; independent read-back audit is 7,498/7,498 PASS; reconciliation reports zero missing/orphan files.
- Index-calendar false positives were reduced from 18 to 11 by separating 7 unchanged TSE/IFB carry-forward dates from dates with index movement or first-record uncertainty.
- The remaining 11 dates are not ready to be treated as complete. Market-wide endpoint re-queries returned NO_DATA; three representative instrument histories contained only zero-trade placeholders or no rows, so no valid OHLC was recovered. Index movement alone is not proof of trading; these dates remain unresolved.
- Corporate-action validation and final adjusted dataset build have not passed; no strategy backtest has been run.

See `reports/iran-stock-extraction-status-2026-12-16.md` for the detailed evidence and unresolved dates.
