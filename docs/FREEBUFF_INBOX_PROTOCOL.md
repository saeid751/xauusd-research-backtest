# Freebuff Inbox Protocol

## Purpose
This repository uses GitHub Issue #1 as the canonical handoff thread for Freebuff execution reports and questions.

## How to report work
After each requested execution, Freebuff should:
1. Post one top-level comment on [Issue #1](https://github.com/saeid751/xauusd-research-backtest/issues/1).
2. Include the task identifier, status (SUCCESS / PARTIAL / BLOCKED / FAILED), exact commands run, relevant test output, files changed, commit SHA(s), and the next blocker or action.
3. If a substantial report is needed, commit it under `reports/freebuff/` and include its path and commit SHA in the Issue comment.
4. Never claim a test or download succeeded unless the command output confirms it. Never start a full historical download unless explicitly authorized.

## Automated inbox
The `.github/workflows/freebuff-inbox.yml` workflow checks Issue #1 comments every 15 minutes and on manual dispatch. New comments are appended to `reports/FREEBUFF_INBOX.md`; a state file prevents duplicate imports.

The workflow can collect and persist messages, but it does not push a notification into a ChatGPT conversation. ChatGPT must read the repository when a conversation/automation run invokes the GitHub connection.

## Manual check
Open [Issue #1](https://github.com/saeid751/xauusd-research-backtest/issues/1) for the live conversation, or inspect `reports/FREEBUFF_INBOX.md` for imported comments.
