# Kaggle notebook connection and mounted-archive verification

**Date:** 2026-12-11  
**Dataset:** `kbpl751/xauusd-historical-archive-20261210`  
**Notebook:** [XAUUSD Full History Research](https://www.kaggle.com/code/kbpl751/xauusd-full-history-research)  
**Notebook ref:** `kbpl751/xauusd-full-history-research`  
**Notebook ID:** `151340885`  
**Verified notebook version:** `4`

## Result

The existing private Kaggle dataset is attached to a private, CPU-only Kaggle notebook. The archive was mounted, all file names and sizes were reconciled, and all 697 manifest SHA-256 hashes were verified from inside the Kaggle runtime.

| Check | Result |
|---|---:|
| Manifest data files | 697 |
| Runtime-mounted data files | 697 |
| Manifest and mounted bytes | 1,254,594,690 |
| SHA-256 hashes checked | 697 |
| Bytes read for hashing | 1,254,594,690 |
| Missing files | 0 |
| Size mismatches | 0 |
| SHA-256 mismatches | 0 |
| Unexpected data files | 0 |
| Kaggle execution | `COMPLETE` |
| Runtime QA | `PASS` |

Runtime output markers:
- `KAGGLE_DATASET_MOUNT_AND_SIZE_VERIFICATION: PASS`
- `KAGGLE_FULL_ARCHIVE_SHA256_VERIFICATION: PASS`

The full SHA-256 pass completed in 41.439 seconds on Kaggle CPU.

## Correct mount path

Kaggle exposes attached datasets under an owner-qualified directory:

```text
/kaggle/input/datasets/kbpl751/xauusd-historical-archive-20261210/
```

Do not assume the path is `/kaggle/input/<dataset-slug>/`. The notebook discovers `TRANSFER_MANIFEST.json` recursively under `/kaggle/input` and verifies the mounted file inventory against the manifest. The archive's `.tar.gz` files may be exposed with a `.bin` suffix; the verifier maps that suffix without renaming or changing source files.

## Connection path and workaround

- Kaggle MCP `initialize` and `tools/list` succeeded.
- Kaggle MCP `save_notebook` returned `Unauthenticated`; the MCP save path was not usable from this Deepnote runtime.
- The official Kaggle SDK's authenticated service endpoint worked directly:
  - `POST https://api.kaggle.com/v1/kernels.KernelsApiService/SaveKernel`
  - `POST https://api.kaggle.com/v1/kernels.KernelsApiService/GetKernel`
  - `POST https://api.kaggle.com/v1/kernels.KernelsApiService/GetKernelSessionStatus`
  - `POST https://api.kaggle.com/v1/kernels.KernelsApiService/ListKernelSessionOutput`
- Authentication used the existing `KGAT_` token from the Deepnote integration. The token was not printed, copied into the repository, or exposed in logs.
- The first notebook version was saved with `QUICK_SAVE` (no compute). Read-back verified:
  - `isPrivate = true`
  - `enableGpu = false`
  - `enableInternet = false`
  - `datasetDataSources = ["kbpl751/xauusd-historical-archive-20261210"]`
- Version 2 exposed an incorrect assumed mount path and failed its assertion. This was a path-discovery issue, not a transfer failure.
- Version 3 used recursive manifest discovery, found the actual owner-qualified mount path, and passed all 697 file-name/size checks.
- Version 4 streamed every mounted data file through SHA-256 (8 MiB chunks), compared each digest to the transfer manifest, and passed all 697 hashes.

## Full SHA-256 integrity verification

The version-4 notebook generated `/kaggle/working/kaggle_full_sha256_verification.json`, which is available in the Kaggle notebook output files. It reports:
- `hashes_checked = 697`
- `bytes_hashed = 1,254,594,690`
- `missing = []`
- `size_mismatches = []`
- `hash_mismatches = []`
- `extras = []`
- `status = PASS`

This verification read the already-mounted files inside Kaggle. It did not download the archive to Deepnote, upload data, or create a new dataset version.

## Scope and limitations

- No dataset upload or new dataset version was created during this connection work.
- No 1.25 GB archive download was performed by Deepnote; Kaggle mounted the existing dataset in place.
- The full SHA-256 verification covers every one of the 697 data files listed in `TRANSFER_MANIFEST.json`.
- December 2026 partial data remains separately quarantined according to the existing QC report; this storage verification does not change that status.
- The notebook is private, CPU-only, and has internet disabled. No GPU or paid compute was requested.

## Reproduction

The saved notebook at the link above contains the version-4 verification. It:
1. locates `TRANSFER_MANIFEST.json` under `/kaggle/input`;
2. maps archive `.tar.gz` names to Kaggle's `.tar.gz.bin` form when present;
3. verifies every expected file name and byte size;
4. streams every file through SHA-256 and compares the digest with the manifest;
5. writes a machine-readable report to the notebook output and fails closed on any mismatch.

## Repository safety

This evidence was recorded on branch `fix/kaggle-remote-verification-only`. No changes were made to `main`, and no pull request was merged.
