# PA-M01-EXP0002 — H1 overlap-aware regime correction

## Purpose
Correct the H1 trading-range classifier used in PA-M01-EXP0001. The v0.1 artifact is preserved unchanged; this is a new experiment because the setup universe and regime labels can change.

## Frozen regime contract
- H1 breakout: completed H1 Close beyond the prior 20-bar High/Low and current H1 range >1.2 × H1 ATR.
- H1 trend/channel: absolute 10-bar Close change >0.8 × H1 ATR and 10-bar directional efficiency >0.25, with direction given by the sign of the Close change.
- H1 trading range: 10-bar directional efficiency <0.20 AND rolling mean of the last 10 adjacent-H1-bar range Jaccard overlaps >0.25.
- Adjacent-bar range Jaccard overlap = intersection length of the two [Low, High] intervals divided by union length.
- Otherwise regime = transition/uncertain and no trend/range-specific setup should be enabled.
- H1 labels become available only at the completed H1 bar close and are joined to M5 by availability timestamp.

## Implementation and tests
- Code revision: `31c05d7383216ba46eb594f8c0bee8e100193ab8`.
- Unit test added to distinguish a low-efficiency overlapping range from a low-efficiency sequence of non-overlapping bars.
- Unit-test workflow was triggered for this revision; final status must be read back before approval.

## Data/run status
- No full-data run has been completed for EXP0002.
- The previous full-data transfer was used by EXP0001. A new full-data transfer must not start until the user explicitly approves the additional transfer.
- Keep DEV 2016–2022, VAL 2023–2024 and 2025+ lockbox untouched.
- Do not compare EXP0002 with EXP0001 as if the code/regime universe were identical.

## Verdict
`READY_FOR_TEST_READBACK_AND_APPROVAL`
