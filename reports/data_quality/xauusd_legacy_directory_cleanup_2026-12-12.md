# XAUUSD legacy data-directory cleanup record — 2026-12-12

## Canonical destination
All durable XAUUSD candles remain in `data/output/xauusd_all/`. No file in that canonical directory was deleted or rewritten by this cleanup.

## Superseded January 2025 sample
The old files under `data/xauusd/2025/01/` were invalid placeholders:
- Bid: 977 bytes, 20 rows, Git blob SHA `40f928e3519c00ce5f681063776de1c999601c55`.
- Ask: 977 bytes, 20 rows, the same Git blob SHA as Bid.
- `STATUS.json` explicitly marked them `INVALID_SAMPLE_DO_NOT_USE`.

The canonical archive contains verified replacements:
- `XAUUSD_2025-01_M1_BID.csv`: 38,280 rows, 2,167,603 bytes, SHA-256 `2f2fa5229e52586d7ec8586a1e6eed0d83e5472ac83fd151b486e760b705f3f3`.
- `XAUUSD_2025-01_M1_ASK.csv`: 38,280 rows, 2,167,481 bytes, SHA-256 `d0d562f3387530b7f4c165a3334aae229d5e127ff24e90424335b04b634c4d0a`.
- Canonical manifest status: `QC: PASS`.

The invalid 977-byte samples are therefore superseded and can be removed without losing valid candle history. Their audit details are retained in this report.

## Superseded December 2026 manifest
The old `data/xauusd/2026-12/manifest.json` described only a Dec 1–4 snapshot, created 2026-12-05:
- Bid M1: 5,638 rows, first Dec 1 00:00 UTC, last Dec 4 21:59 UTC.
- Bid M5: 1,126 rows.
- The canonical archive root now has a later Dec 1–10 partial snapshot: Bid 12,581 rows and Ask 12,586 rows. Its current QC record marks the partial month `FAIL/PARTIAL` because five Ask-only timestamps exist. It remains excluded from completed-month research.
- The canonical root contains the newer partial files, bundle and `dec_2026_partial.json`; the old Dec 1–4 manifest is redundant.

## Superseded nine-month manifest
The old `data/xauusd/manifest.csv` covered only March–November 2026. It is not the full-history manifest. The canonical root contains the 283-month `manifest.json` / `manifest.csv` and the raw-file hash index.

## Cleanup scope
The cleanup was executed on the research branch. The invalid January sample pair and its status file, the old Dec 1–4 manifest, the nine-month manifest, the obsolete 2027 plan and the stale legacy README were deleted. The two historical audit/source notes and the old nine-month manifest were copied to `reports/data_quality/`; the obsolete plan was preserved there as a clearly labelled legacy JSON record. The current archive guide is `docs/XAUUSD_ARCHIVE_GUIDE.md`.

Post-cleanup tree verification found zero files under `data/xauusd/`. All 697 files (including all 566 completed-month M1 CSVs) in `data/output/xauusd_all/` remain present with unchanged inventory and total byte count 1,254,594,690. No calendar configuration in `data/calendar/`, code, test, or canonical candle file was deleted. The only durable candle archive remains the flat canonical root.
