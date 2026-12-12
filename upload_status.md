# Upload status

- Kaggle upload NOT executed.
- Runtime credential check on 2026-12-11:
  - Environment variables KAGGLE_KEY, KAGGLE_API_TOKEN, KGAT_* are absent.
  - ~/.kaggle has no credential file.
- The uploader `scripts/kaggle_rest_upload.py` reads `KAGGLE_KEY` or `KAGGLE_API_TOKEN` from the environment and falls back to an empty string, so it cannot authenticate in this runner.
- Do not re-request tokens. Do not print credential values.
- If a credential is injected into the runner later, run:
  python3 scripts/kaggle_rest_upload.py --source-dir data/output/xauusd_all --execute --dataset-ref kbpl751/xauusd-historical-archive-20261210
- After upload, verify remote file names, sizes, and SHA256 against source files and record results here.
