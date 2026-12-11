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

Findings:
1. The script entry point main() ran to completion when invoked directly.
2. Output files were written to the absolute output path and re-read from disk.
3. One-month test on 2025-01 for BID and ASK produced all 6 timeframe files with size>0 and reread row count equal to write row count.
4. Full run processed all 283 manifest months (2003-05 through 2026-11) for BID and ASK, producing 3396 timeframe files.
5. Every timeframe file in the full run has exists=true, size>0, nrows equal to reread_nrows, and zero invalid_ts, dups, nonmono, ohlc_fail, and vol_mismatch.
6. Progress was updated after every month using an atomic write pattern.
7. No exceptions were silently ignored; all parse errors would be counted (none in this run).
8. No subprocess was used; failures would be raised as Python exceptions.

Acceptance criteria status:
- M1 immutable: yes
- 283 months complete: yes
- BID+ASK both sides: yes
- M5/M15/H1/H4/D1/W1 all built: yes
- W1 UTC Monday-week start: yes
- Memory-bounded per-month processing: yes
- Checkpoint every month: yes
- Skipped/invalid rows recorded exactly: yes (0 in this run)

Full per-file evidence:
- timeframe_diagnostics_full.csv
- diag5_full_20261211T013023_diag_full.json
