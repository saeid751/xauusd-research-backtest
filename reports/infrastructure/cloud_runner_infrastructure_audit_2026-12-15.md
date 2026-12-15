# Cloud Runner — Multi-market data infrastructure and extraction readiness audit

Date: 2026-12-15
Branch: `infra/multi-market-cloud-runner-2026-12-15`
Machine-generated JSON: `reports/infrastructure/cloud_runner_audit_2026-12-15.json`, `reports/infrastructure/multi_market_capacity_plan_2026-12-15.json`
Generator: `scripts/cloud_runner_infra_audit.py` (read-only on market data)

---

## 1. Actual Cloud Runner infrastructure audit

Measured with `os.statvfs`, `/proc/meminfo`, `os.cpu_count`, `platform`.

| Item | Measured value |
|---|---|
| Platform | Linux gVisor x86_64, Python 3.12.3 |
| Workspace mount `/workspace` | 9p, 21 GiB quota (20.04 GiB statvfs), **10.32 GiB used**, **9.72 GiB free** |
| Ephemeral root `/` | 10.02 GiB total, 9.997 GiB free, ephemeral (not persistent) |
| `/dev/shm` | 2.0 GiB tmpfs, ephemeral |
| Host-backed mounts (`/etc/hosts`, `/.agent37/bin`) | 1.6 TiB / 988 GiB free — platform internals, not user archive storage |
| Inodes on `/workspace` | 2,728,112 total; 2,694,435 free (1.2% used) |
| RAM | 8.0 GiB total; 7.77 GiB available; swap 0 |
| CPU | 4 cores |
| Disk expansion | No API exposed. The 21 GiB quota is assigned by the platform and cannot be expanded by the agent. |
| Persistence | `/workspace` persists within a chat/checkpoint, but the platform caps checkpoints at 4 GiB. `/` and `/dev/shm` are lost on restart. Do not treat `/tmp` or `/dev/shm` as persistent. |
| Additional cost | Not published in this environment. A platform quote is required. No purchase or upgrade was made. |

**Capacity conclusion:** the current workspace cannot safely host the full multi-market historical plan. It also cannot host the full crypto history alone with the required 30% headroom.

### Phase 1 — Project state reconciliation

- Working branch before this work: `research/combined-10y-21m-backtest-2026-12-10`, HEAD `571f44c9` (equal to GitHub remote branch tip).
- Local changes were present before this task (staged gap classification, `scripts/audit_raw_m1_archive.py`, `scripts/kaggle_rest_upload.py`); preserved untouched.
- `crypto/` exists only locally (untracked) and is **absent on GitHub**.
- Protocol file `docs/ASSISTANT_GLOBAL_WORK_PROTOCOL_FA.md` is **absent on the working branch** but exists on branch `docs/assistant-global-work-protocol`; it was read via the GitHub API (`5a3f1e2d`).
- Other GitHub branches contain separate work: `fix/crypto-kline-validation-2026-12-15` (Deepnote crypto pilot: `scripts/crypto/pilot_binance_m1_daily.py`, `tests/test_crypto_pilot_validation.py`, `docs/audits/crypto-extraction-readiness-2026-12-15.md`, `docs/MULTI_MARKET_SOURCE_MATRIX.md`), `audit/extraction-readiness-2026-12-15` (TSETMC/XAUUSD/crypto audits). This workspace did not have those files; they were reviewed but not copied over.
- Findings reused: Binance Vision license (CC BY-NC-SA 4.0 non-commercial), Spot ms→µs switch on 2025-01-01, USD-M header aliases, COIN-M schema not implemented, hard-link not supported on this class of filesystem (our publisher uses `O_EXCL`, not `os.link`).

## 2. Multi-market storage capacity calculation

Measured inputs (this session):
- Crypto Nov 2026 raw CSV: 360 files, 74,773,518 bytes → **6,231,126 bytes per symbol-month**.
- Crypto Nov 2026 processed parquet (9 TF): 108 files, 45,336,501 bytes → **3,778,042 bytes per symbol-month**.
- Daily ZIP sample BTCUSDT 1m 2026-11-01: 65,729 bytes vs CSV 221,509 bytes → **ZIP/CSV ratio 0.297**.
- Dukascopy M1 CSV sample (283 monthly files): 2,017,246 bytes per side per month.
- XAUUSD monthly bundle average: 925,116 bytes.
- Index CFD/futures factor: 1.5× the Dukascopy FX CSV size (conservative planning assumption, not a download measurement).
- EURUSD coverage 2003-05..2026-11 = 283 months; Dow proxy 2013-09..2026-11 = 159 months; Nasdaq proxy 2011-01..2026-11 = 191 months; crypto 12 symbols = **1,051 symbol-months**.

| Workload | Size (GiB) |
|---|---:|
| XAUUSD existing verified archive (preserved) | 1.339 |
| Crypto existing verified Nov 2026 (preserved) | 0.113 |
| Crypto remaining raw extracted CSV (1,051 symbol-months) | 6.099 |
| Crypto remaining processed parquet (M1..MN1) | 3.698 |
| *Crypto raw compressed ZIP option (informational; replaces extracted CSV)* | *1.811* |
| EURUSD raw CSV Bid+Ask (283 months) | 1.063 |
| EURUSD processed parquet | 0.319 |
| Dow Jones proxy raw + processed | 1.165 |
| Nasdaq proxy raw + processed | 1.399 |
| Temporary processing working set (one month) | 0.009 |
| Manifests, QC, checkpoints, backtest reserve | 2.000 |
| **Total payload** | **19.017** |
| **Safe requirement with 30% headroom** | **24.722** |

Disk preflight result: **FAIL** — free 9.72 GiB < required 24.72 GiB; deficit ≈ 15.0 GiB.
Crypto full history alone: payload 9.797 GiB → safe 12.736 GiB → **FAIL** (deficit ≈ 3.0 GiB).
If crypto raw is kept only as verified ZIP (no extracted CSV retained): crypto payload 5.509 GiB → safe 7.162 GiB, which fits 9.72 GiB free — but this changes the storage contract and needs approval; no extraction was started.

Target: **≥100 GiB usable persistent capacity** (safe requirement 24.7 GiB + future markets/backtests). **150 GiB is the preferred option.** These are planning targets, not authorization to pay.

## 3. Free vs paid infrastructure alternatives

### Free (no payment)
- **GitHub Releases** (private repository): source code, manifests, QA reports; binary archives as Release assets (≤2 GiB per asset, ≤1000 assets per release, no total release size cap). Not yet used for the new data; would require an authenticated upload session.
- **Kaggle private datasets**: free; already used for XAUUSD as verified 47-part archive. Do not retry the large single-dataset upload (blocked: 429/499/504).
- **Hugging Face datasets**: free large hosting; not verified in this project — needs a separate review.
- **Compressed-raw option** inside the current workspace: fits crypto alone (7.16 GiB safe vs 9.72 GiB free) but not the full multi-market plan.

### Paid or requiring approval
- **Cloud Runner persistent volume expansion** (100 GiB target, 150 GiB preferred): cost not published; requires a platform quote and explicit user approval.
- **FirstRate Data** (paid): YM/NQ M1 from 2008, continuous contracts, commercial-use license for derived outputs, raw redistribution prohibited; price shown on vendor page (YM updates ~$99.95/year).
- **CME Group DataMine** (paid/entitlement): official YM/NQ; exact M1 catalogue product to confirm.
- **Nasdaq official index data / S&P DJI** (licensed/paid): official NDX/IXIC/DJIA; redistribution restricted; free full-history M1 not established.
- **HistData Pro / Tick Data / Tiingo** (paid options) for EURUSD; free HistData M1 is bid-only and EST year-round.

No purchase, upgrade, or subscription was requested or performed.

## 4. Recommended storage architecture

Defined in `docs/STORAGE_ARCHITECTURE.md` and implemented in `scripts/multi_market_infra.py`:

- Separate layers per market root: `raw/incoming`, `raw/immutable`, `raw/validated`, `processed`, `quality_control`, `manifests`, `checkpoints`, `backtest_inputs`, `backtest_results`, `tmp`.
- Exclusive no-overwrite publishing (`publish_exclusive`), atomic metadata writes (`atomic_write_json`), SHA-256 manifest verification (`verify_manifest`), checkpoint/resume (`save_checkpoint`, `load_checkpoint`, `plan_resume`), disk preflight with 30% headroom (`disk_preflight`).
- UTC timeframe boundaries validated for M1/M5/M15/M30/H1/H4/D1/W1 (Monday start) / MN1 (calendar month).
- Provider adapters: Dukascopy pinned version; Binance Spot / USD-M / COIN-M kept separate with timestamp-unit detection.
- Destinations: GitHub for code/docs/manifests/QA; Kaggle (private) / GitHub Releases for verified archives; verify count/size/SHA-256/read-back after each upload.
- Preserve existing XAUUSD archive and NOV 2026 crypto dataset untouched; keep XAUUSD 47-part strategy.

## 5. Identified risks and technical limitations

1. **Disk shortage:** full plan needs 24.72 GiB safe capacity; 9.72 GiB free. Do not start extraction.
2. **Persistence cap:** checkpoints max 4 GiB; workspace is not a durable multi-GB archive.
3. **Protocol file missing from working branch** (exists on separate branch) — read via API; should be added or referenced explicitly.
4. **Dual crypto layouts:** Freebuff `crypto/` (Nov 2026 verified) vs Deepnote `scripts/crypto/` + `reports/validation/` + `data/crypto_inventory/` (5-file pilot). They are not merged; consolidation is needed to avoid duplicate work.
5. **Binance timestamp unit bug:** `crypto/scripts/extract_core_month.py` assumed microseconds; historical Spot files before 2025-01-01 are milliseconds. Fixed in this branch.
6. **Binance license:** CC BY-NC-SA 4.0 non-commercial; raw data private; commercial use needs a separate written license.
7. **Binance REST API HTTP 451**; symbol status/liquidity/volume health cannot be verified. S3 bucket listing endpoint not formally documented (dated snapshot only).
8. **COIN-M parser** not implemented (distinct schema); blocked explicitly.
9. **Index instruments undefined:** cash index vs futures vs CFD proxy; Dow/Nasdaq require a user decision; licensing is not free for official data.
10. **EURUSD license:** Dukascopy terms are personal non-commercial; HistData free M1 is bid-only/EST; redistribution permission not verified.
11. **Kaggle large single-dataset upload blocked** (429/499/504); keep 47-part private datasets.
12. **GitHub Actions CI blocked** by account billing/spending limit (from PROJECT_MEMORY); tests must run locally.
13. **No environment tokens present** in commands/reports; no secrets written.
14. **XAUUSD remains NEEDS_REVIEW** (gaps/derived missing); do not claim completeness.
15. **Incomplete-month MN1 rule** still not exercised on a real partial month.
16. **HYPE coverage** starts 2026-10; symbol coverage differs; do not assume uniform history.

## 6. Existing verified data inventory

| Dataset | Path | Count | Size | Verification |
|---|---|---:|---:|---|
| XAUUSD flat archive | `data/output/xauusd_all/` | 4,650 files | 1,437,919,677 bytes (1.339 GiB) | Preserved; earlier inventory; verdict NEEDS_REVIEW; 47 private Kaggle parts verified earlier |
| Crypto Nov 2026 processed | `crypto/processed/*_2026-11.parquet` | 108 files (12 symbols × 9 TF) | 45,336,501 bytes | Re-hashed this session: 108/108 match, 0 mismatch/missing; manifests 15; raw CSV 362 |
| Crypto trial | `crypto/processed/*_2026-12-13*`, `*_2026-11_MN1*` | trial files | — | Earlier PASS + read-back PASS |

Independent check this session: 108 Nov 2026 manifest SHA-256 entries matched `crypto/processed/` files; 0 mismatches.

## 7. Required code changes and test results

Added:
- `scripts/multi_market_infra.py` — storage layout, disk preflight, 30% capacity planner, exclusive no-clobber publish, atomic writes, manifest build/verify, checkpoint/resume, UTC timeframe boundary validation, 5-market config, Binance Spot/USD-M parser with ms/µs detection and COIN-M block.
- `scripts/cloud_runner_infra_audit.py` — reproducible read-only audit/plan generator.
- `tests/test_multi_market_infra.py` — **23 tests, all PASS** (disk preflight, headroom, resume, no-overwrite, conflict, checkpoint recovery, manifest consistency, hash verification, market config, timeframe boundaries, Spot ms/µs, USD-M aliases, COIN-M block, bad close-time, inf, taker-buy bounds).
- `crypto/scripts/extract_core_month.py` — fixed timestamp unit detection (ms before 2025-01-01, µs from 2025-01-01).
- `docs/STORAGE_ARCHITECTURE.md`, `docs/MULTI_MARKET_SOURCE_MATRIX.md`, this report.

Checks run:
- `python3 -m unittest tests.test_multi_market_infra` → `Ran 23 tests ... OK`.
- `python3 -m compileall -q scripts/multi_market_infra.py scripts/cloud_runner_infra_audit.py tests/test_multi_market_infra.py` → exit 0.
- `python3 scripts/cloud_runner_infra_audit.py` → wrote JSON reports; preflight `ok=false` (disk).
- Existing test suite excluding `tests/test_audit_raw_m1_archive.py`: **215 tests in 24.1s → 214 pass, 1 pre-existing failure**. The failure is `tests.test_extraction_logic.DownloadClassificationTests.test_partial_csv_from_nonzero_cli_exit_is_rejected`, because the real file `data/raw/dukascopy/bid/xauusd-m1-bid-2025-01-01-2025-02-01.csv` exists (mtime 2026-12-09). It is unrelated to this change and was not modified.
- `tests/test_audit_raw_m1_archive.py` hangs: the pre-existing staged-modified `scripts/audit_raw_m1_archive.py` does not exit on a tiny synthetic fixture (reproduced with a 15s timeout). This is pre-existing working-tree state and was not modified.
- No existing validation rule was weakened.

## 8. Exact next action requiring user approval

1. **Storage (required first):** approve one of:
   - expand persistent storage to **≥100 GiB (prefer 150 GiB)** — requires a platform quote and explicit approval; **or**
   - approve a private-destination workflow (GitHub Releases / Kaggle private) plus the **compressed-raw-only** option (crypto alone fits: 7.16 GiB safe vs 9.72 GiB free); **or**
   - authorize deleting only non-verified/non-data workspace files to free space (never original data).
2. **Crypto scope:** confirm Spot only or Spot + USD-M + COIN-M, and confirm the Binance Vision non-commercial/private-only condition.
3. **Index instruments:** choose Dow Jones and Nasdaq: accept Dukascopy CFD proxy (`USA30.IDX/USD`, `USATECH.IDX/USD`) or require official/paid futures (FirstRate/CME/Nasdaq/S&P DJI).
4. **EURUSD:** accept Dukascopy personal non-commercial terms for local research.
5. **GitHub:** approve pushing branch `infra/multi-market-cloud-runner-2026-12-15` (no PR, no main change).

No extraction or download was started. No paid service was bought. XAUUSD/stock files were not modified.
