# XAUUSD missing final session minute — flatten safeguard (2026-12-16)

## Defect

`last_expected_open_minute_mask()` originally marked only the final expected-open M1 timestamp before a scheduled closure. If that exact timestamp was absent from the source archive, reindexing the expected mask onto observed rows returned `False` for the preceding observed candle. A position could therefore remain open across the scheduled weekend/session closure.

Concrete affected pattern:
- Expected final minute: `2019-03-15 20:59:00Z` (Friday 16:59 ET).
- Observed final candle: `2019-03-15 20:58:00Z`.
- Next observed session: Sunday `2019-03-17 22:00:00Z`.

Before the fix, neither observed row was marked for scheduled-session flattening.

## Change committed

- `market_sessions.py`: when the scheduled final expected minute is missing, mark the immediately preceding observed minute only if:
  1. it is exactly one minute before the missing final slot;
  2. a later observed bar exists after the scheduled close, proving the input is not simply truncated at its end; and
  3. the next observed bar is not an immediate boundary print.
- Gaps longer than one minute are not guessed or treated as safe flatten points.
- Existing behavior for a present final expected minute is unchanged.

Commits:
- Logic: `513a459dbda5e901a8ff0ff2e75c0f9cb2b53931`
- Regression tests: `f475e74154f5a5188a29c4f4891370ecc7fa2f65`

## Regression coverage

Added tests for:
- normal final-minute-present behavior;
- one-minute missing final slot with a later session present (flatten on prior observed candle);
- truncated input with no later observation (do not infer a close).

An isolated Python reproduction of the updated selection logic passed 5/5 cases, including the three regressions above plus multi-minute-gap and immediate-boundary-print safeguards. This is a focused logic check, not a run of the repository test module.

## Test execution status

- Deepnote source and test files were synchronized to the isolated XAUUSD PR23 QA project.
- The complete `qa/tests/test_market_sessions.py` module ran successfully in selected-block Deepnote run `7aa8eeb7-0d70-4d04-9fc3-1fc8815b94e8`: **34 tests passed, 0 failed, 0.367 s**.
- Exact synchronized source SHA-256: `1e8dd6db9ca2180e7ee8d8ea68371cfee49b3a0d788e40cab6a48fc3a0e9282a`.
- Exact synchronized test SHA-256: `17397bc9dcb3e13fad62a57ea0379990ed3bbd3f9266d09f08e5efb6cdf442c8`.
- GitHub Actions runs `49689536399` and `49689529268` failed before runner allocation (`runner_id=0`, empty steps). The Deepnote execution is the actual successful test evidence; GitHub CI remains infrastructure-blocked.

## Safety and scope

- Raw BID/ASK archive: unchanged.
- No extraction, market-data download, MTF rebuild, strategy backtest, or paid operation.
- No change to `main`; PR #23 remains open, draft, and unmerged.
