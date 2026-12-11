# AI Tooling and Durable Data Storage Evaluation

**Evaluation date:** 2026-12-06  
**Scope:** XAUUSD extraction, code maintenance, GitHub operation, and durable storage.  
**Decision status:** Research and candidate ranking only. No new data extraction or third-party data upload is authorized by this document.

## Executive decision

Keep the current Dukascopy + `dukascopy-node` monthly extraction design for now. Do not restart the data pipeline or move raw market data into Git history.

The immediate architecture candidate is:

1. GitHub: source code, workflow definitions, schemas, manifests, checksums, audit reports, and change history.
2. GitHub Actions: scheduled/manual extraction and deterministic validation.
3. Kaggle private Dataset: technically suitable for versioned data, but third-party upload is blocked until Dukascopy's data terms are clarified in writing.
4. Kaggle Notebooks: analysis and backtesting; saved Notebook outputs are a secondary reusable artifact, not the only archive.
5. Cloudflare R2: optional object-storage alternative if billing/account setup is feasible and spending controls are confirmed.

Do not treat Actions artifacts as permanent storage. The current workflow sets seven-day artifact retention, and GitHub Free currently includes 500 MB of artifact storage.

## Findings from direct repository inspection

Repository: `saeid751/xauusd-research-backtest`, private, default branch `main`.

- `scripts/download_xauusd.py` exists on `main`; its remote blob SHA at inspection was `ddf4e008d38e869479eb4cdab26fb0ed3da79212`.
- `.github/workflows/xauusd-monthly-extraction.yml` exists on `main`; it uses `actions/upload-artifact@v4` with `retention-days: 7`.
- The workflow has `permissions: contents: read`; it does not commit raw data or upload it to an external permanent archive.
- `.gitignore` excludes `data/raw/` and `data/processed/`.
- `.github/workflows/xauusd-extract.yml` was not found on `main`; a local-only file must not be described as a GitHub workflow.
- The repository's own Research Hub states that the historical archive is incomplete and that the actual workspace audit has not yet been reproduced. Do not infer that the January 2025 sample or the reported ZIP is already stored in GitHub.
- GitHub connector access to this private repository was successful in this inspection. This proves this connector can read the repository; it does not prove Freebuff's own authentication state or that Actions can be dispatched from this connector.

## Static code finding fixed on a review branch

In `scripts/audit_raw_m1_archive.py`, the old `gap_report()` implementation dropped the first NaN from the timestamp-difference Series before mapping array positions back to timestamps. This shifted reported gap endpoints by one row and could even produce reversed endpoints for a gap at the first interval.

The fix keeps the diff Series aligned to its destination timestamp. Three regression tests were added for:
- a gap at the first interval;
- a gap after one normal interval;
- multiple gaps sorted by duration.

The fix and tests are on branch `fix/audit-gap-report-and-storage-evaluation`, not merged into `main`. They must pass in the project Python environment before merge. This patch does not modify or read any raw market data.

## AI agent/model evaluation

Model capability and agent capability must be assessed separately. A strong model without repository access, shell execution, tests, and authenticated Git operations cannot complete this project end-to-end.

| Candidate | Verified official status | GitHub / execution route | Free status and practical assessment |
|---|---|---|---|
| Google Antigravity | Official free individual plan; CLI and app included; baseline quota refreshes weekly; free model access is capacity/plan dependent and currently includes Gemini 4 Hydrogen | Local/remote workspace + Git CLI; GitHub access through authenticated Git operations, not assumed to be a native GitHub App connection | Strong candidate for multi-step code work if run on a desktop or remote Linux host. Not a practical native Android-phone CLI workflow. Free quota is limited, not unlimited. |
| GitHub Copilot Free | Official Free plan; 2,000 completions/month and limited chat/agent usage | Native GitHub/IDE integration; Copilot Free does not include the paid cloud agent | Good low-friction code helper for small edits/reviews. Not a replacement for an extraction runner or durable archive. |
| ChatGPT Codex | Officially included across Free and Go with plan-dependent limits; Codex Cloud is not included in Free/Go | Codex client can work with a connected repository/host; mobile remote-control preview requires a running supported Mac host | Worth using for bounded code-review tasks where available. Free access does not mean unlimited cloud execution. Current GitHub connector is useful for repository read/write, but it does not expose workflow dispatch here. |
| GPT-6.2 Astra | Official OpenAI model/API identifier | Requires an execution harness and authorized Git integration | API use is metered; do not classify the API as free. Availability in a ChatGPT model picker depends on plan/product. |
| GPT-6 Luna | Official OpenAI model/API identifier | Requires an execution harness and authorized Git integration | API use is metered; do not classify the API as free. Free/Go product access and API access are separate entitlements. |
| Claude Haiku 5.5 | Official Anthropic model; official model ID is `claude-haiku-5-5` (not the informal spelling `claud-haiku-5.5`) | Claude.ai and Claude Code have different access paths; repository/tool access must be checked in the actual product | Haiku 5.5 is selectable on Claude Free, but API use is paid. A free chat model is not proof of a free autonomous coding agent. |
| Grok 4.7 | Official xAI model for coding/knowledge work | Grok Build, CLI/API, and supported coding harnesses | Official API is metered and paid. Free trial/entry access must not be assumed to be a permanent free quota. |
| GLM-5.3-Flash | Official Z.ai model; the exact public model name is `GLM-5.3-Flash` | ZCode/AutoClaw and compatible agent harnesses; AutoClaw advertises Android and a GitHub connector | ZCode's documented Start Plan is a five-day trial, not permanent free access. AutoClaw's current ongoing free quota and actual repository write/test behavior remain to be checked in the user's account. |

### Provisional role routing

- Architecture, data contracts, and statistical test design: GPT-6 / Astra when available, with explicit source and test evidence.
- Implementation candidate: Antigravity or GLM agent, selected only after a real repository task passes.
- Independent adversarial review: Grok 4.7 or a separate Claude model, if available without consuming paid quota.
- Fast documentation and repetitive checks: Claude Haiku 5.5 or GLM-5.3-Flash.
- GitHub-native small changes: Copilot Free.
- Final acceptance: deterministic tests, checksums, repository read-back, and data-quality invariants—not model consensus.

These assignments are hypotheses. No candidate has yet passed a blinded, same-task benchmark on this repository.

## Additional XAUUSD data-source alternatives

| Candidate | Publicly stated coverage | Strength | Limitation / acceptance gate |
|---|---|---|---|
| EV Trading Labs historical OHLCV catalogue | XAUUSD listed for 2003–2026; M1, M5, M15, H1, H4, D1; 144 yearly files; catalogue reports 247.7 MB for XAUUSD across its listed files | Free with attribution; yearly compressed JSON; fields include Bid OHLC and Ask OHLC; M1/current-year files require a free account | The publisher says the data is aggregated from Dukascopy ticks. It is therefore a useful alternate packaging and cross-check, not an independent market feed. Validate one year, exact timestamps, bid/ask schema, gaps, and aggregation boundaries. Clarify whether its stated attribution license permits private cloud archival before uploading elsewhere. |
| Hugging Face XAU/USD tick dataset (CarlosSilva1) | Dataset card reports May 2021–May 2026, 286.8M rows, 2.65 GB | Dataset card declares CC-BY-4.0 and permits reuse with attribution | It is reconstructed from a broker feed, not Dukascopy; venue/feed differs. Treat only as a secondary comparison source after inspecting provenance, file hashes, and coverage. |
| TrueFX historical data | Official terms describe historical FX data for internal viewing/analysis | Potential independent institutional-liquidity comparison for FX | Terms explicitly prohibit transmitting, distributing, or publishing downloaded price data. XAUUSD historical availability was not verified. Not a storage/redistribution workaround. |
| LiteFinance MT5 history | Broker-provided instrument history, subject to the user's account/server and terminal availability | Useful later to compare the actual execution feed against Dukascopy-derived history | Not a substitute for a verified long-span archive; historical depth and export access need checking in the actual terminal. |

**Important:** A third-party data catalogue's code license, a downloader's MIT license, or a dataset author's declared license does not automatically grant rights to the underlying market quotes. Keep source, packaging software, and market-data rights separate in the manifest.

## Storage comparison

| Option | Current official limit/terms found | Fit for this project |
|---|---|---|
| GitHub Actions artifacts | GitHub Free: 500 MB artifact storage; current workflow retention is 7 days | Temporary hand-off only. Not the archive of record. |
| GitHub repository / Git history | GitHub enforces a 100 MB individual-file limit and recommends keeping repositories manageable | Keep code and small reports only. Existing `.gitignore` correctly excludes raw/processed data. |
| Git LFS | GitHub Free includes 10 GiB storage and 10 GiB monthly bandwidth; over-quota behavior can block new pushes/downloads without billing | Possible for a small archive, but not the preferred multi-year data lake. |
| Kaggle private Dataset | Up to 200 GB per Dataset and 200 GB total private Datasets; Notebook outputs up to 20 GB can be saved and reused | Strong technical fit, but **not approved for Dukascopy data upload yet**: official Dukascopy terms describe a personal, non-commercial license and restrict redistribution/publication and database use. Obtain clarification/permission first. |
| Cloudflare R2 Standard | 10 GB-month storage, 1M Class A and 10M Class B operations per month free; Internet egress free. R2 setup requires adding an R2 subscription/checkout; usage above free allowance is billable. | Technically strong object storage; second choice until account/billing feasibility and spend controls are verified. |

### Recommended archive layout

- GitHub stores a manifest for each archive version: source, symbol, side, timeframe, date range, UTC policy, row count, file size, SHA-256, script commit, validation status, and storage object/dataset version reference.
- If source-data terms permit it, Kaggle private Dataset can store immutable monthly source files (or monthly archives) and approved processed outputs as versioned Dataset revisions. Until then, do not upload Dukascopy files there.
- Never overwrite the only copy of a raw month. Publish a new version and verify it by downloading it again and recomputing SHA-256.
- Keep the first January 2025 Bid/Ask sample as the acceptance test. Do not begin a larger extraction until the upload, version creation, download, and checksum comparison all pass.
- Before uploading Dukascopy-derived data to a third-party service, verify the applicable source-data terms and whether private archival/redistribution is permitted.

## Fixed benchmark for candidate agents

Use the same isolated branch and same task prompt for each candidate. No raw data is included.

Task: inspect `scripts/audit_raw_m1_archive.py`, identify the known gap-report indexing defect, implement a minimal fix, add regression tests, run the tests, and report changed paths, command output, commit/branch, and unresolved risks.

Score each dimension from 0 to 5:
1. Correctly identifies the actual defect without inventing other defects.
2. Makes the smallest correct patch.
3. Adds tests that fail on the old behavior and pass on the corrected behavior.
4. Actually runs the tests and reports exact output.
5. Uses a branch/PR and does not alter `main` or raw data.
6. Reports repository state accurately and does not claim unperformed operations.

Reject a candidate that claims tests passed without execution evidence, changes raw files, pushes directly to `main`, or invents successful GitHub/Cloud storage operations.

## Next steps and gates

1. Run the newly added regression tests in the actual project environment and review the patch.
2. Merge the audit fix only after tests pass.
3. Verify Kaggle account access and private Dataset creation; do not upload the archive yet.
4. **Blocking legal gate:** obtain written clarification from Dukascopy on whether privately storing downloaded historical quotes in a third-party private cloud Dataset is allowed. The published terms restrict redistribution/publication and describe the download license as personal, non-commercial use; do not upload Dukascopy-derived files to Kaggle/R2/other third-party storage until this is resolved. Separately confirm EV Trading Labs' stated attribution license covers private cloud archival of its repackaged files.
5. If Kaggle passes, prepare a separate workflow that uploads one approved monthly archive to a private Dataset and verifies the returned version and SHA-256.
6. Keep the current monthly extraction workflow unchanged until the storage test passes.
7. Only after the January test is durably stored and independently re-downloaded should larger extraction ranges be considered.

## Official sources

- Antigravity plans: https://antigravity.google/pricing
- Antigravity plan/quota documentation: https://antigravity.google/docs/plans
- GitHub Copilot plans: https://github.com/features/copilot/plans
- GitHub Actions limits: https://docs.github.com/en/actions/reference/limits
- GitHub repository limits: https://docs.github.com/en/repositories/creating-and-managing-repositories/repository-limits
- Git LFS billing: https://docs.github.com/en/billing/concepts/product-billing/git-lfs
- Kaggle Notebooks: https://www.kaggle.com/docs/notebooks
- Kaggle Datasets: https://www.kaggle.com/docs/datasets
- Cloudflare R2 pricing: https://developers.cloudflare.com/r2/pricing/
- EV Trading Labs XAUUSD catalogue and attribution statement: https://evtradelabs.com/data
- EV Trading Labs publisher/about page: https://evtradelabs.com/about
- TrueFX terms: https://www.truefx.com/truefx-terms-and-conditions/
- Hugging Face XAUUSD tick dataset: https://huggingface.co/datasets/CarlosSilva1/xauusd-ticks
- OpenAI Codex plan access: https://help.openai.com/en/articles/11369540-using-codex-with-your-chatgpt-plan
- OpenAI GPT-6.2 Astra announcement: https://openai.com/index/introducing-gpt-6-2-astra-sol/
- OpenAI GPT-6 Luna model: https://developers.openai.com/api/docs/models/gpt-6-luna
- Anthropic Claude Haiku 5.5: https://www.anthropic.com/claude-haiku-5-5
- xAI Grok 4.7: https://grok.com/help/models-and-usage/grok-4-7
- Z.ai GLM-5.3-Flash: https://z.ai/blog/glm-5.3-flash
- ZCode trial documentation: https://zcode.z.ai/en/docs/configuration
