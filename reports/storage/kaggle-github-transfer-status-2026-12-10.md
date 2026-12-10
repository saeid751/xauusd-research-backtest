# Kaggle + GitHub archive transfer status — 2026-12-10

## Scope
Continue the approved free-only XAUUSD storage workflow. No paid GitHub Actions usage, no increase to spending limits, no public release, no deletion, and no main-branch changes.

## Kaggle live audit
Dataset: `kbpl751/xauusd-historical-archive-20261210` (private).

A read-only Kaggle API request was executed from the existing Deepnote notebook using the connected Kaggle credentials:
- HTTP 200
- 6 files returned
- no next page

Files reported by Kaggle:
- `xauusd/2025/01/STATUS.json` — 1,355 bytes
- `xauusd/2025/01/xauusd-m1-ask-2025-01-01-2025-02-01.csv` — 977 bytes
- `xauusd/2025/01/xauusd-m1-bid-2025-01-01-2025-02-01.csv` — 977 bytes
- `xauusd/2026-12/manifest.json` — 682 bytes
- `xauusd/AUDIT_CONSISTENCY.md` — 1,535 bytes
- `xauusd/manifest.csv` — 4,135 bytes

The January 2025 Bid/Ask files are already documented as invalid 20-row probes and must remain excluded from research. The dataset does not currently contain the monthly candle bundles required for the 120-month + 21-month archive. No Kaggle dataset version was created or modified.

## GitHub destination
The repository ignores `data/archive/` and `data/recovery/` to prevent accidental commits of large raw bundles. A flat destination directory was therefore explicitly created on the existing research branch with:
`data/archive/xauusd/monthly/README.md`

The README defines the required flat layout and 141 source-bundle target. It explicitly states that the directory currently contains only the README, not the monthly data bundles.

GitHub commit for the README: `d425b42922a7aeabf1608b8f2e73778f708c4dd9`.
Verified README blob SHA: `ba93e9168a1fadd62f9a78bd753cfeca2cb4b88a`.
The change is on `research/combined-10y-21m-backtest-2026-12-10`; it is not on `main`.

## Execution constraints and next step
- GitHub Actions jobs are blocked before runner allocation by the account billing/spending-limit error.
- The Deepnote project contains the tested scripts and tests but no `.tar.gz` archive bundles or monthly candle CSVs.
- Kaggle API authentication is available from the existing notebook; the Kaggle package is not installed, but read-only API access through `requests` succeeded.
- The actual source bundles are not currently accessible in the connected execution workspace. Do not create a Kaggle dataset version or claim transfer until the real source bundles are available and pass the strict archive audit.
- Once source bundles are staged, upload a new private Kaggle dataset version, verify file sizes and SHA-256 hashes, and transfer the same verified flat bundle set to GitHub without merging to `main`. Do not upload the invalid January sample as research data.
