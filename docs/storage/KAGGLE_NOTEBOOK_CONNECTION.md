# Kaggle notebook connection and mounted-archive verification

**Date:** 2026-12-11  
**Dataset:** `kbpl751/xauusd-historical-archive-20261210`  
**Notebook:** [XAUUSD Full History Research](https://www.kaggle.com/code/kbpl751/xauusd-full-history-research)  
**Notebook ref:** `kbpl751/xauusd-full-history-research`  
**Notebook ID:** `151340885`  
**Verified notebook version:** `3`

## Result

The existing private Kaggle dataset is attached to a private, CPU-only Kaggle notebook and was successfully mounted and checked from inside the Kaggle runtime.

| Check | Result |
|---|---:|
| Manifest data files | 697 |
| Runtime-mounted data files | 697 |
| Manifest bytes | 1,254,594,690 |
| Runtime-mounted bytes | 1,254,594,690 |
| Missing files | 0 |
| Size mismatches | 0 |
| Unexpected data files | 0 |
| Kaggle execution | `COMPLETE` |
| Runtime QA | `PASS` |

Runtime output marker: `KAGGLE_DATASET_MOUNT_AND_SIZE_VERIFICATION: PASS`.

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

## Scope and limitations

- No dataset upload or new dataset version was created during this connection work.
- No 1.25 GB archive download was performed by Deepnote for the runtime check; Kaggle mounted the existing dataset in place.
- The runtime verification checked all manifest names and file sizes. It did **not** compute SHA-256 for all 697 remote files.
- Three earlier SHA-256 spot checks (two historical M1 CSV files and one monthly bundle) had passed; this does not replace full-archive hash verification.
- December 2026 partial data remains separately quarantined according to the existing QC report; this notebook's mount check does not change that status.
- The notebook is private, CPU-only, and has internet disabled. No GPU or paid compute was requested.

## Reproduction

The saved notebook at the link above contains the version-3 runtime check. It:
1. locates `TRANSFER_MANIFEST.json` under `/kaggle/input`;
2. compares every expected file name and size with the mounted directory;
3. maps archive `.tar.gz` names to Kaggle's `.tar.gz.bin` form when present;
4. fails closed on missing files, size mismatches, or unexpected files.

## Repository safety

This evidence was recorded on branch `fix/kaggle-remote-verification-only`. No changes were made to `main`, and no pull request was merged.
