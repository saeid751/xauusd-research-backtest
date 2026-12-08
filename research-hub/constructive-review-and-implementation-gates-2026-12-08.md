# Consolidated Constructive Review and Implementation Gates

**Date:** 2026-12-08  
**Repository:** `saeid751/xauusd-research-backtest`  
**Branch:** `research/constructive-review-consolidated-2026-12-08`  
**Status:** Review/specification only. No strategy code, downloader, raw data, workflow, or default-branch content changed by this document.

## Purpose

This document consolidates the constructive findings from the repository/methodology reviews into one actionable record. It distinguishes:

- **Retain:** sound decisions that should remain the project's baseline.
- **Improve:** useful corrections that should be incorporated before implementation.
- **Prove first:** hypotheses or proposed thresholds that require evidence and must not be treated as facts.
- **Blocked:** work that must not proceed until a dependency is resolved.

The detailed statistical-methodology audit remains available in [statistical-methodology-audit.md](statistical-methodology-audit.md). The repository's [current-status.md](current-status.md) remains the data-status record; reported workspace figures there are not upgraded to independently verified facts by this review.

## 1. Overall decision

**Retain the core research architecture; do not replace it wholesale.**

The reviews do not establish a reason to abandon:
- XAUUSD as the first reference market;
- Dukascopy M1 Bid and Ask as separate source streams;
- UTC as canonical raw time;
- higher-timeframe construction from audited M1;
- immutable raw data, manifests, checksums and explicit QC;
- deterministic event definitions and causal signal timing;
- broad vectorized screening followed by event-driven execution simulation;
- Development / Validation / untouched Lockbox separation;
- complete experiment history, including failed and negative results.

The recommended changes are safeguards and implementation refinements, not a new market-data or strategy methodology.

## 2. Data acquisition, integrity and storage

### Retain
1. Keep raw Bid and Ask independently recoverable; never replace them with a spread-only series.
2. Keep UTC timestamps in raw storage and convert to session time only in derived research features.
3. Derive M5/M15/H1/H4/D1/W1 from the approved M1 source where coverage exists; do not fabricate bars for periods with no M1.
4. Preserve verified raw files as immutable artifacts. A correction or re-extraction must create a separately versioned artifact with provenance.
5. Keep code, schemas, manifests, QC reports, experiment definitions and hashes in GitHub. Put large raw archives in a versioned archive/Release/object store only after the actual upload URL, size and checksum are verified.

### Improve
- Make each manifest entry verifiable against the actual bytes: SHA-256, byte size, schema, timestamp bounds, row count, source, retrieval parameters, tool version and QC results.
- Reconcile Bid/Ask by timestamp sets and price fields, not just row-count similarity. Preserve and report Bid-only and Ask-only timestamps with source-file and row provenance.
- Report duplicate groups and conflicting OHLC before any deduplication. Never silently let `keep="last"` conceal conflicting records.
- Make downloads resumable and idempotent. Validate in a temporary location and promote atomically only after all checks pass.
- Record aggregation boundary, timezone, OHLC rule, volume semantics, missing-minute policy, source hashes and code commit for every derived timeframe.

### Prove first — do not adopt as universal rules
The following suggested numeric thresholds are **not approved as universal acceptance criteria**:
- Bid/Ask row-count difference below 2%;
- maximum timestamp gap of six hours;
- final timestamp within one calendar day of month-end.

They can reject valid market schedules or accept misaligned data. Any thresholds must be derived from the verified instrument session calendar and tested against known complete and incomplete periods.

### Current data gate
The archive is still reported as partial. The raw M1 audit script has not yet been reproduced against the actual Freebuff workspace files in the current evidence record. Therefore:
1. Confirm access to the existing workspace without downloading or recreating files.
2. Run the existing raw M1 audit once against the existing files and preserve its complete reports.
3. Reconcile Bid/Ask anti-joins, duplicate/conflicting OHLC, file hashes, invalid rows and monthly coverage.
4. Audit derived timeframes against source bars and documented boundaries.
5. Complete missing historical source coverage only after a separately approved scope and source plan.
6. Obtain direct D1 history for periods before M1 exists; do not synthesize pre-M1 D1.

## 3. Session calendar and January 20, 2025

The 89 non-flat, positive-volume rows reported on 2025-01-20 remain **unresolved**. The hypothesis that they are valid observations during a special Dukascopy holiday schedule is plausible but not proven.

Required read-only checks:
- inspect every affected Bid and Ask row, OHLCV and timestamp;
- verify Bid/Ask timestamp correspondence and spread behavior;
- compare with the official Dukascopy special trading-break notice and calendar, accounting for the source timezone;
- inspect extraction timestamp conversion and the session validator;
- where feasible, compare the exact interval with an independent source retrieval.

**Do not delete these rows, classify them as valid, or change the session calendar until the evidence distinguishes a source-data issue, timezone issue, calendar-model issue and validator issue.**

Calendar rules must use the correct DST conversion. New York 17:00 is not a fixed UTC hour throughout the year. A federal holiday is not automatically equivalent to a full XAUUSD closure; use instrument-specific published trading breaks.

## 4. Signal definitions and causal timing

### Retain
- ICT/price-action patterns should be event records, not hindsight labels.
- Separate event origin, formation, confirmation, first executable entry, mitigation, invalidation and expiry.
- Long execution uses Ask to enter and Bid to exit; short execution uses Bid to enter and Ask to exit, for a Bid/Ask feed.
- A signal requiring the close of bar t cannot be filled at that same already-observed close unless the execution model proves that quote was executable after confirmation.

### Improve before implementation
- Implement explicit temporal state machines for FVG, Sweep, Pivot and OB.
- Add bearish OB symmetry; define tie handling, strict penetration versus touch, session crossing, maximum age, mitigation, invalidation and expiry.
- Validate NaN/Inf and boundary conditions.
- Add future-perturbation tests: changing future observations must never change past features, labels, confirmations or signals.
- Store event-time and information-availability/confirmation-time separately. Signal, order submission, quote, fill and exit must not be collapsed into one timestamp.
- Add hand-calculated reference cases for same-bar SL/TP ambiguity and deterministic precedence.

The current temporal specifications are not complete implementations. No ICT component should be marked complete until its lifecycle and tests are implemented.

## 5. Backtest engine and execution model

**Recommended architecture: hybrid, not pure vectorized.**

1. Use vectorized feature/signal generation for broad candidate screening.
2. Use an event-driven simulator for selected candidates and final comparisons.
3. Cross-check selected candidates so screening and event-driven implementations agree on signal timestamps and event eligibility.

The event-driven engine must model:
- separate Bid/Ask entry and exit prices;
- order state and execution timing;
- SL/TP intrabar ordering;
- session boundaries and forced exits;
- position limits, daily limits and risk sizing;
- spread, slippage and other costs as explicit source/broker scenarios;
- deterministic handling of same-bar ambiguity.

If finer-grained data cannot resolve the order of intrabar hits, SL-first may be used as a conservative **simulation assumption**, not represented as observed execution truth.

Do not conflate Dukascopy historical Bid/Ask spread with the user's separate LiteFinance MT5 statement that their broker currently displays zero spread. Any broker comparison needs its own feed and evidence.

News filters must remain disabled unless a reliable historical calendar with timestamps, timezone and revision policy is available. Do not invent slippage or cost multipliers from unsupported estimates.

## 6. Statistical validation and experiment control

The detailed specifications and limitations are preserved in [statistical-methodology-audit.md](statistical-methodology-audit.md). The main implementation gates are:

- Freeze the hypothesis family, deterministic rules, primary metric, split boundaries and trial-counting policy before Validation/Lockbox use.
- Keep Development for discovery, Validation for selection and the Lockbox untouched until the final pre-registered evaluation.
- Count every tested configuration, including failed, abandoned and negative trials. Separate execution attempts from statistical hypothesis trials.
- Use Walk-Forward, dependence-aware uncertainty estimates and appropriate block-based resampling; naive random shuffling of price bars is not a valid general null model.
- Treat DSR and PBO as diagnostics, not proof of edge. Record trial universe, return frequency, serial dependence, correlated configurations, missing observations, tie policy and independent numerical reference comparisons.
- Ensure Sharpe observations match the actual return sampling frequency; do not automatically substitute trade count for observation count.
- Validate WFE with unique ownership of OOS observations; distinguish Flat from Missing; document any natural IS overlap.
- For circular shifts, distinguish exact enumeration from Monte Carlo and state shift-invariance assumptions.
- For stratified permutation, define the exchangeability unit and permute at the appropriate cluster level.
- Add tests for invalid inputs, ties, NaN/Inf, zero variance, insufficient samples, equal split sizes and deterministic outputs.

### Experiment Ledger
The proposed ledger is useful, but the initial JSONL approach is not production-safe for concurrent writers. Prefer SQLite transactions and unique snapshot identifiers. Store parameter hashes **and** actual data/split artifact hashes; validate parent links, artifact existence and state transitions. Record environment/lockfile hashes, seeds, code commit and dirty state. Protect the record with append-only snapshots or a hash chain. Never store credentials or secrets.

Do not treat the supplied DSR/PBO code or seven proposed tests as passed: the audit record explicitly says they were not executed.

## 7. Storage and repository architecture

- GitHub is suitable for code, documentation, schemas, small manifests and audit reports.
- Large binary data should not be committed as ordinary Git blobs without measuring actual compressed size, repository history growth and platform limits.
- A Release/object-storage design is a candidate for large immutable data, but it is not complete until an actual upload and retrieval have been verified by URL, byte size and SHA-256.
- Do not assume the presence of a ZIP or a reported hash proves that a Release asset exists.
- Keep the project portable across XAUUSD, Dow Jones, EURUSD, Nasdaq, Iran equities and crypto through market-specific adapters, but validate each source/instrument's session, contract and price semantics before reuse.

## 8. Freebuff ↔ GitHub: corrected diagnosis and safe recovery path

### Verified from current repository connection
The ChatGPT GitHub connection can read the private repository and currently reports `push: true`. This proves that **this GitHub connector** has repository write permission; it does not prove that the separate Freebuff GitHub app is installed for this repository or that a particular Freebuff Cloud chat is connected to the correct branch.

### Official Freebuff workflow
The current Freebuff documentation says:
- In Cloud, GitHub is connected from the GitHub button in the project header.
- The Freebuff GitHub app must be authorised and granted read/write access to the target repository.
- The repository must then be selected and connected in the Cloud project.
- Each Cloud chat has its own working copy; edits are not shared automatically.
- The Cloud agent is expected to push, after which the resulting branch can be fetched/checked out.
- If a repository is missing, use Manage GitHub access. If a push is rejected, verify read/write access and whether the branch moved; sync before retrying.
- The documentation distinguishes Cloud from legacy Web surfaces; legacy Web does not have the same integration tools.

Official references:
- [Git and deploy](https://docs.freebuff.page/git-and-deploy/)
- [Local to Cloud](https://docs.freebuff.page/local-to-cloud/)
- [Cloud workspaces](https://docs.freebuff.page/cloud/)
- [Integrations](https://docs.freebuff.page/integrations/)

### Correction to the earlier diagnosis
A missing `GITHUB_TOKEN` or `GH_TOKEN` in the workspace shell is **not, by itself, proof that Freebuff Cloud cannot push**. The supported Cloud workflow uses Freebuff's connected GitHub app/integration. Do not create or paste a personal access token merely to compensate for a missing shell environment variable unless Freebuff's current documentation/support specifically requires it.

### Safe diagnostic sequence
1. Identify whether the current Freebuff session is a Cloud chat or a legacy Web/app-builder session.
2. Verify the exact repository is `saeid751/xauusd-research-backtest`, not another similarly named repository.
3. Verify the Freebuff GitHub app is installed for this exact private repository with read and write access.
4. Verify the Cloud chat is connected to the intended repository and branch.
5. Inspect current branch, working tree and remote state read-only.
6. If the branch moved, fetch/sync and reconcile; never force-push or overwrite `main`.
7. Verify a successful push by checking the exact remote branch and commit SHA on GitHub.

**Status:** Root-cause correction and supported recovery path documented. The Freebuff account/session itself has not been operated from this ChatGPT session, so its app installation and Cloud-chat state remain unverified. Do not claim the Freebuff issue is fixed until a push from the actual Freebuff Cloud chat is confirmed on GitHub.

## 9. Ordered implementation gates

| Order | Work | Gate / evidence required | Status |
|---:|---|---|---|
| 1 | Restore/verify Freebuff GitHub path | Correct Cloud surface, app read/write, exact repo/branch, successful remote push SHA | BLOCKED pending in-app verification |
| 2 | Reproduce raw M1 audit on existing workspace | Full reports, hashes, anti-joins, duplicates, coverage | PENDING |
| 3 | Resolve Jan 20, 2025 89-row issue | Row-level Bid/Ask and official schedule/source evidence | PENDING |
| 4 | Audit derived timeframes and calendar | Source-bar reconciliation, boundaries, DST and gap classification | PENDING |
| 5 | Complete approved historical coverage | Source-backed completeness and verified archive artifacts | BLOCKED by data gaps |
| 6 | Freeze deterministic strategy catalogue | Exact temporal rules, causality and executable price basis | IN PROGRESS / specification only |
| 7 | Implement and test research/backtest engine | Unit, property, integration and reference-case tests | NOT STARTED |
| 8 | Execute pre-registered statistical evaluation | Development/Validation/Lockbox, full trial ledger, robustness | BLOCKED until prior gates pass |

## 10. Explicit non-actions and non-claims

- No 10-year extraction is authorised by this review.
- No healthy month should be re-downloaded merely to repeat a completed test.
- No raw file should be deleted, overwritten or silently quarantined.
- No change to the default branch or merge of this review branch is made here.
- No strategy is declared profitable or a winner.
- No DSR/PBO, ICT state-machine or Ledger test is marked passed without a real execution record.
- No Freebuff fix is claimed until the actual Freebuff Cloud push is verified.
- No code implementation is authorised by this document alone.

## 11. Final recommendation

Keep the existing core architecture. Prioritise the Freebuff native GitHub connection and read/write verification, then reproduce the raw-data audit and resolve the January 20 session anomaly. Only after data and temporal definitions pass their gates should implementation begin. Use a hybrid screening/event-driven backtest and a hardened, transaction-safe experiment ledger. Preserve every negative result and never promote a research hypothesis to a validated strategy without independent out-of-sample evidence.

## 12. Freebuff Cloud → GitHub connection verification (2026-12-08)

This section records a connection/permission verification only. No code, data, raw file or workflow was changed.

| Item | Observed result |
|---|---|
| Freebuff surface | **Cloud chat** (Cloud workspace at `/workspace/chats/...`, a git worktree of the shared bare repository, `previewHostname` supplied by the Cloud runtime). Not Legacy Web / Website Builder. |
| Repository connected to this project | `saeid751/xauusd-research-backtest` (private), `origin` = `https://github.com/saeid751/xauusd-research-backtest.git`. Confirmed identical to the requested repository, not a similarly named one. |
| GitHub write permission | Freebuff's connected GitHub account reports `admin: true`, `maintain: true`, `push: true`, `pull: true` for this private repository. |
| Transport used | Freebuff's internal managed GitHub connection (`cloud_git` fetch/pull/push). No `GITHUB_TOKEN`/`GH_TOKEN` lookup and no personal access token was used or created. |
| Shell `git fetch` without the managed transport | Fails with `fatal: could not read Username for 'https://github.com'`. This is expected: the Cloud shell deliberately holds no GitHub credentials, so it is **not** a repository-permission fault. |
| Corrective action in the UI | None required. The GitHub section of the project header and *Manage GitHub access* need no change because the managed connection already reads and writes this repository. |
| Guide branch state from GitHub | Remote `research/constructive-review-consolidated-2026-12-08` head = `d205f7a94fe4ffc2d4d50189cffc0f9c825d406d` (`docs: link consolidated constructive review`). |
| Local copy before verification | The branch did not exist in this Cloud worktree at all (only `freebuff/...` and `freebuff-base` were present), so there was nothing to diverge. It was fetched through the managed connection and created locally at exactly `d205f7a…406d`. |
| Remote vs local comparison | Identical: local branch head = remote branch head = `d205f7a…406d`, no local commits ahead, none behind, no force push used. |
| `main` | Untouched. Remote `main` remains `aa1833f87bcfa152766e6228fd798de8e70b7d7e`. |

Verification record of the push that carries this section is appended below once the commit exists.

**Push verification record.** Commit `fffe2a3890da2ad26eb7c584d53dfa7190fb7bb4` carries Section 12. It and this one-line addendum are pushed together to `research/constructive-review-consolidated-2026-12-08` as a plain fast-forward of `d205f7a…406d` (no force, `main` not touched). The record is therefore accurate only in the form that actually reached GitHub.
