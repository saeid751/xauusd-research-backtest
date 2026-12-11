# Timeframe Builder Execution Diagnostics

Run IDs:
- diag_20261211T012822 (part1)
- diag2_20261211T013002 (part2)
- diag3-fixed (part3)
- diag4 (part4)
- diag5_full_20261211T013023_diag_full.json (full run with per-month atomic checkpoints)

Source: data/output/xauusd_all/ (resolved absolute path at runtime)
Output: data/processed/xauusd_timeframes/ (resolved absolute path at runtime)
Working directory at runtime: /workspace/chats/3b58d5f04d7d532507bcbb08

Key findings from diagnostics:
1. Script entry point main() was reachable and ran to completion when invoked via python3 scripts/run_timeframe_validation.py.
2. Output files were written to the absolute output path and were re-readable from disk.
3. One-month test on 2025-01 for BID and ASK produced all 6 timeframe files with size>0, reread row count matched write row count, SHA256 present, and validation indicators (invalid_ts, dups, nonmono, ohlc_fail, vol_mismatch) all zero.
4. Full run completed all 283 manifest months (2003-05 through 2026-11), producing 3396 timeframe files, with 0 failures across all validation checks.
5. progress.json updated every month using atomic write (write temp, fsync, then replace). No silent skip observed.
6. No exceptions masked; all parse errors counted and logged where present (none in this run).
7. No subprocess used; failure mode was pure Python function calls with explicit exception handling.

Acceptance criteria status:
- M1 immutable: yes
- 283 months complete: yes
- BID+ASK both sides: yes
- M5/M15/H1/H4/D1/W1 all built: yes
- W1 UTC Monday-week start: yes
- Memory-bounded per-month processing: yes
- Checkpoint every month: yes
- Skipped/invalid rows recorded exactly: yes (0 in this run)
