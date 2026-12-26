# Archive manifest

Repository: `saeid751/xauusd-research-backtest`  
Branch: `research/profitable-setup-ai-opinions-archive-2026-12-26`  
Root: `research-hub/ستاپ سودده/`

## Files
- `README.md` — archive index, provenance, scope, limitations.
- `raw/consultation-01_original.txt` — source `Pasted text(8).txt`.
- `raw/consultation-01_metadata.yaml` — source metadata.
- `raw/consultation-02_original.txt` — source `Pasted text(9).txt`.
- `raw/consultation-02_metadata.yaml` — source metadata.
- `raw/consultation-03_original.txt` — source `Pasted text(10).txt`.
- `raw/consultation-03_metadata.yaml` — source metadata.
- `reviewers/01_independent_protocol_audit.md`
- `reviewers/02_independent_reviewer_2.md`
- `reviewers/03_independent_reviewer_3.md`
- `reviewers/04_independent_reviewer_4_prism.md`
- `reviewers/05_independent_reviewer_5.md`
- `derived/AI_REVIEW_SYNTHESIS_2026-12-15.md`
- `derived/OPINION_COMPARISON.md`
- `derived/discovery_engine_critical_findings.md`
- `derived/method_family_review.md`
- `supplemental/2026-12-18_independent_architecture_report.txt`
- `provenance/MISSING_OR_UNVERIFIED_SOURCES.md`
- `provenance/setup-discovery-tracker.md` — historical tracker snapshot; not a current live status.
- `provenance/SOURCE_SHA256SUMS.txt` — SHA-256 values of original Library source files.

## Integrity checks performed
- All three raw consultations were fetched back from this archive branch and compared against the existing canonical raw copies on branch `research/canonical-xauusd-edge-architecture-2026-12-18`; all three matched exactly (same Git blob SHA).
- All five reviewer files were fetched back and compared against their source files on branch `research/g4-simulator-v2`; all five matched exactly.
- The AI synthesis was fetched back and compared against the source branch; it matched exactly.
- The two supplemental Library files `Pasted text(5).txt` and `Pasted text(6).txt` were byte-identical (SHA-256 above); one copy was archived.
- No existing files on other branches were changed. This archive is on a new branch and was not merged into `main`.

## Not included
- Full ChatGPT account export ZIP; the old email link was expired/unretrievable.
- Original full text of missing legacy consultations or reviewer submissions; no reconstruction has been fabricated.
- Kaggle upload; not performed because no Kaggle connector/API session is available in this ChatGPT tool environment.
