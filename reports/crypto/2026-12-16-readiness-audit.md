# Crypto readiness audit — 2026-12-16

## Scope and evidence

This report records the verified state after correcting the Binance Vision COIN-M CSV header aliases.

### Completed and verified

- Updated `scripts/crypto/coinm_kline_validation.py` to normalize the observed COIN-M header names `quote_volume` and `taker_buy_quote_volume` to the canonical COIN-M base-asset volume fields. This mapping is confined to the COIN-M parser; Spot and USD-M parsing is unchanged.
- Added regression test `test_headered_zip_accepts_binance_vision_coinm_volume_aliases`.
- Deepnote full regression suite: **29/29 PASS** (run `b36a1d39-225f-4ee1-84e8-2ac79b887875`).
- Deepnote local archive/backtest smoke test: **PASS** (run `459546b3-6410-464f-8c8e-7a42fc382a97`). Five pre-existing Spot/USD-M ZIPs were read, each with 1,440 rows; the EMA 9/21 execution/cost pipeline ran on 5-minute bars. This is engineering smoke coverage only, not an edge result.
- COIN-M live one-day pilot: **PASS** (run `17a60487-fa13-4d35-9951-265d95b7752d`). The existing local ZIP was reused after checksum verification; no second ZIP download occurred. It contains 1,440 ordered UTC minutes, zero missing minutes, zero duplicates, ZIP CRC PASS, 100% row coverage, and matching source/download SHA-256 `400750770d6e314ac6988dee5e189cfcfb13b46a066f958a78364e9ee4020c24`.
- Updated the smoke-test notebook to exclude the separate COIN-M pilot ZIP from the five-file Spot/USD-M inventory assertion.

### Existing raw archive

The separate branch `research/crypto-data-archive` contains five immutable Binance Vision daily M1 pilot ZIPs, total **329,787 bytes**:
- Spot: 3 ZIPs, 207,106 bytes.
- USD-M: 2 ZIPs, 122,681 bytes.

The manifest is `data/crypto/binance/MANIFEST_2026-12-16.json` and records per-file byte counts and SHA-256 hashes. The COIN-M pilot ZIP is currently in the Deepnote Crypto Backtest Engine QA project, not in that five-file GitHub archive branch.

## Still blocked / not complete

1. **Historical archive:** only the five daily Spot/USD-M pilot ZIPs are in the GitHub archive branch. The full historical archive has not been extracted or independently verified. Do not describe the crypto archive as complete or ready for full historical OOS backtesting.
2. **Kaggle destination:** no private Crypto dataset has been created and no files have been uploaded. The dedicated Kaggle token was previously verified active for owner `kbpl751`, but destination metadata lookup is permission-denied/inconclusive. The live Kaggle MCP tool list does not expose a dataset-creation operation.
3. **Kaggle CLI:** the installation block exists in the Deepnote notebook but has not been executed. Installing it requires explicit user approval.
4. **Bulk historical download:** the previous estimate was approximately 8.21 GB archive data plus working headroom. No bulk download was performed. It requires explicit user approval.
5. **GitHub Actions:** the Crypto workflow failed immediately before any job steps on two attempts; no job logs or step details were available. This is an unresolved CI execution/access issue, not evidence that the Deepnote tests failed. Deepnote regression and smoke tests passed independently.

## Current conclusion

The **backtest engine and pilot data path are smoke-tested**, including the corrected COIN-M parser. The project is **not ready for full historical strategy backtesting** until the historical dataset is acquired, stored in the approved private destination, and independently read back with complete manifests and hashes.

No main-branch merge, raw-data deletion, paid service, or bulk download was performed.


## Superseding evidence correction — 2026-12-16 07:25 local review

The earlier "Still blocked / not complete" Kaggle statements above are historical and are superseded by later successful execution evidence in the separate **Crypto Market Data Extraction QA** project. Do not use the older statements as the current status.

### Kaggle pilot — completed and read-back verified
- Private dataset: `kbpl751/crypto-market-data-archive`; the extraction project's current README records dataset ID `14436475`.
- Kaggle CLI 2.2.5 installation succeeded in the extraction project (not in the separate backtest-engine project).
- Kaggle CLI dataset listing returned the exact dataset ref; the remote file listing returned exactly three Spot CSV members.
- Independent `kaggle datasets download --unzip` read-back completed successfully. For all three Spot files, the SHA-256 of the CSV member from the original source ZIP exactly matched the SHA-256 of the downloaded Kaggle CSV:
  - BTCUSDT 2024-12-31: 215,734 bytes; SHA-256 `a213238fa1b0d7b4aab40d165433760aff584fca83df782aadca786fcae8575c`.
  - BTCUSDT 2025-01-01: 222,493 bytes; SHA-256 `c85bf92e1dc232e8bdedb05fd3a111174c73c5acf2094a1a3233c99a061c9d48`.
  - ETHUSDT 2025-01-01: 219,592 bytes; SHA-256 `4cec4210cb8ae4415eb9d95183237ede6116e82f8a3b293b89248eaec8e4bdd0`.
- Important scope: Kaggle contains the three extracted Spot CSV members, not byte-identical copies of the original ZIP containers. The original five ZIPs remain mirrored in GitHub branch `research/crypto-data-archive`; no USD-M or COIN-M upload to Kaggle is verified.
- The latest extraction notebook kernel subsequently showed `No module named kaggle` in a CLI preflight block, consistent with a restarted/different runtime. This does not invalidate the earlier successful remote read-back; do not claim the CLI is currently installed in every project/kernel.

### Current engine QA — reverified
- Latest full regression run `04bf4b90-b9ca-48d9-8f7e-6694cd0c465a`: **29/29 PASS**.
- Latest local five-ZIP smoke run: **PASS**; all five cached ZIPs loaded with 1,440 rows each, and EMA 9/21 cost/execution plumbing ran on M5 bars. It remains an engineering smoke test only, not evidence of strategy edge.
- Latest COIN-M parser pilot run `63a5e754-a47a-4ab6-b644-d1e48727040b`: **PASS**, 1,440 ordered UTC rows, source ZIP SHA-256 `400750770d6e314ac6988dee5e189cfcfb13b46a066f958a78364e9ee4020c24`, with COIN-M volume semantics kept separate.
- The engine project machine is currently stopped. No new run was started during this read-only audit.

### Remaining gate
The historical archive is still only a five-ZIP pilot. Full historical extraction (previous estimate approximately 8.21 GB plus working headroom), full destination mirroring/read-back, comprehensive gap/coverage reconciliation, and historical OOS strategy backtesting remain incomplete. No bulk download was started because it requires separate explicit approval. No main-branch merge or raw-data deletion occurred.


### GitHub Actions follow-up — 2026-12-16
- The latest two workflow runs on this branch remain failed: Extraction regression run `49699086994` and Crypto engine/parser run `49699087009`.
- Both jobs in each run report `runner_id: 0` and an empty `steps` array. The GitHub job-step API also returns no steps, and the job-log download endpoint returns 404 (no log blob).
- This is consistent with the jobs failing before a runner starts; there is no evidence here of a Python test failure or YAML-step failure. Deepnote's independent regression suite remains the executable test evidence.
- No workflow rerun was triggered because it would consume GitHub Actions capacity and the failure provides no code-level diagnostic to fix.
