# XAUUSD 21-month source inventory audit

**Audit date:** 2026-12-10  
**Target window:** 2025-03-01 inclusive to 2026-12-01 exclusive (21 calendar months)  
**Status:** PARTIAL — 12 months independently verified in GitHub Actions artifacts; nine earlier months have no verified GitHub-hosted raw source in the inspected inventories. Freebuff local workspace inventory is still required.

## 1. Exact coverage

| Period | Months | Current evidence |
|---|---:|---|
| 2025-03..2025-11 | 9 | No matching monthly raw artifact or release asset found in inspected GitHub inventories |
| 2025-12..2026-11 | 12 | 12 monthly Actions artifacts from successful run 48271096026; raw Bid/Ask bundles and QC reports |
| Total | 21 | 12/21 verified from currently accessible GitHub-hosted artifacts |

The nine missing months are: 2025-03, 2025-04, 2025-05, 2025-06, 2025-07, 2025-08, 2025-09, 2025-10, 2025-11.

## 2. GitHub inventory evidence

- Inspected all 468 retained GitHub Actions artifacts across five API pages.
- Inspected all 112 GitHub Releases.
- No monthly raw-data artifact for 2025-03..2025-11 was found.
- No release asset for those nine months was found.
- Release tag `xauusd-recovery-21m-2025-03_2026-11-v1` exists but has zero assets.
- The Release `data-2026-03_2026-11` also has zero assets, despite an older Freebuff report describing a local 2026-03..2026-11 Bid-only bundle. Metadata/manifests are not raw candle files.

## 3. Verified 12-month source

Successful Actions run: [48271096026](https://github.com/saeid751/xauusd-research-backtest/actions/runs/48271096026)

It contains 12 monthly artifacts for 2025-12..2026-11, plus a timeframe report. The run's monthly jobs and annual build completed successfully. Each monthly artifact is approximately 1.8–2.1 MB and includes raw/research data plus report/manifest. The published one-year QC report records 100% expected-session coverage, 0 missing expected M1 minutes, 100% Bid/Ask timestamp alignment, and 0 negative in-session spread rows.

Do not re-download these 12 verified months.

## 4. Kaggle dataset status

Dataset: `kbpl751/xauusd-historical-archive-20261210`

- API authentication and metadata access: PASS.
- Current dataset file listing: six files only.
- January 2025 Bid and Ask CSVs are the same 977-byte 20-row sample; both share the same Git blob SHA and are explicitly marked `INVALID_SAMPLE_DO_NOT_USE`.
- The nine-month manifest is metadata only; the corresponding monthly candle files are not present in the Kaggle file listing.
- No Kaggle file was uploaded, overwritten, or deleted during this audit.

## 5. Read-only Freebuff inventory code

Draft PR #19: [Add read-only source audit](https://github.com/saeid751/xauusd-research-backtest/pull/19)

Branch: `recovery/21m-missing-month-source-audit`

Files:
- `scripts/audit_missing_21m_sources.py`
- `tests/test_missing_21m_source_audit.py`

The script scans supplied local roots, hashes candidate source files, and lists matching members inside ZIP/TAR archives. It performs no network calls, downloads, extraction, or source-file modifications. It was improved to avoid counting the exclusive end month of a monthly filename as actual coverage.

Independent validation in the Deepnote Python 3.13 project:
- `compileall`: PASS
- Unit tests: **6/6 PASS**
- End-to-end test: found a March file inside a generically named ZIP and correctly did not count April (the exclusive end month).

GitHub Actions CI for PR #19 failed before executing any steps: both Python 3.11 and 3.12 jobs report empty `steps=[]`. This is a runner/job-startup failure, not a reported Python test failure. The same pre-step failure occurred in the Freebuff inbox monitor run 48469064198, so the new Issue #1 task comment was not automatically imported into `reports/FREEBUFF_INBOX.md`.

## 6. Required next action

Freebuff must run the script in the existing workspace, adding the exact path to the prior workspace cache if it is mounted:

```bash
python3 -m compileall -q scripts/audit_missing_21m_sources.py tests/test_missing_21m_source_audit.py
python3 -m unittest tests.test_missing_21m_source_audit -v
python3 scripts/audit_missing_21m_sources.py \
  --root data \
  --root artifacts \
  --root .scratch/dukascopy-project \
  --root "$HOME/.scratch/dukascopy-project" \
  --root "$HOME/artifacts" \
  --root /tmp
```

If any of the nine months are found, stage them separately and validate Bid/Ask, row counts, UTC bounds, order, duplicates, OHLC, alignment, spread and SHA-256. Do not overwrite any original file.

If the nine months are not found in the local workspace, stop and request explicit authorization before a new nine-month Dukascopy extraction. Do not start a full ten-year extraction, do not repeat verified months, do not merge PR #19, and do not modify `main`.

## 7. Honest conclusion

The 21-month archive is **not complete**. Twelve months (2025-12..2026-11) are verified; nine months (2025-03..2025-11) remain unverified and are the exact scope of the Freebuff local-cache search. Kaggle is not yet a complete usable archive.
