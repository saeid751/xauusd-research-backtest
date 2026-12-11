# Upload status

- Kaggle upload NOT executed.
- Reason: no valid credential in runner. Checked environment variables KAGGLE_KEY, KAGGLE_API_TOKEN, KGAT_* — all absent. Also confirmed ~/.kaggle directory has no credential files.
- Project Settings in Freebuff may contain a Kaggle secret. If it exists there, the runner must be checked for why the secret is not injected into the shell that runs the uploader. Do not re-request tokens. Do not print credential values.
- If a credential becomes available in the runner, run:
  python3 scripts/kaggle_rest_upload.py --source-dir data/output/xauusd_all --execute --dataset-ref kbpl751/xauusd-historical-archive-20261210
- After upload, verify remote file names, sizes, and SHA256 against source files and record results in this file.
