# XAUUSD structurally verified pre-launch raw data

This collection registers the **95 structurally verified months** from 2003-05 through 2011-03 as a separate healthy-raw-data class.

- 95 months; 190 BID/ASK CSV files.
- 3,484,616 BID rows and 3,484,616 ASK rows.
- All 190 source-file SHA-256 values match the frozen raw archive manifest.
- Structural audit: 95/95 `NOT_VERIFIED_STRUCTURAL_PASS`.
- No raw file was downloaded, changed, deleted, or duplicated in this operation.

## Important boundary

Classification is `STRUCTURAL_PASS_COVERAGE_UNVERIFIED`. It means file integrity and structural checks passed; it does **not** certify that every minute expected under the actual historical pre-live trading calendar is present. The live-session calendar must not be retroactively assumed valid for 2003–2011.

These months are therefore stored as structurally healthy raw data, but are **not yet admitted to the backtest-ready PASS/Parquet dataset**. That is a separate eligibility decision.

Source archive: `xauusd-complete-data-2026-12-17`  
Audit report: `evidence/xauusd_not_verified_95_repair_report.json`
