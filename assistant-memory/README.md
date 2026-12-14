# Assistant Persistent Memory System

**Purpose:** A durable, cross-project operating memory for the assistant. This directory is the first recovery point when conversation history or model memory is missing.

## Mandatory startup sequence
1. Read `docs/ASSISTANT_GLOBAL_WORK_PROTOCOL_FA.md` from branch `docs/assistant-global-work-protocol`.
2. Read this directory's `START_HERE.md`.
3. Read `CURRENT_STATE.md`, then relevant decision/market/project logs.
4. Verify live repository, files, data sources, scheduled jobs, and project state before acting. Notes are pointers and historical evidence, not proof that a live resource is unchanged.
5. Do not repeat completed work. Respect approval boundaries: no expensive downloads, paid services, destructive changes, or merges to the default branch without explicit approval.

## Update sequence
After each meaningful work session, update:
- `CURRENT_STATE.md` with verified state, blockers, next action, and evidence.
- `DECISIONS.md` when a decision or reusable lesson is made.
- `daily/YYYY-MM-DD.md` with the work performed, results, failures, and links.
- Relevant project-specific records; do not duplicate large datasets here.

Daily reports should also be archived here with source URLs, retrieval timestamps, and explicit labels for fact, analysis, hypothesis, and recommendation.

## Data policy
This is a knowledge and audit trail, not a raw market-data archive. Keep large immutable raw data in its approved canonical storage. Store manifests, hashes, compact summaries, code references, and verified artifact links here. Never claim an artifact exists without read-back verification.

## Branch policy
This system is being introduced on `assistant/persistent-memory-system`. Do not merge it into `main` or any other protected/default branch without the user's explicit approval.
