# Plan A — Expanded 17-Family Price-Action Event Screen

## Run identity
- Workflow: https://github.com/saeid751/xauusd-research-backtest/actions/runs/52791087219
- Artifact ID: 18255844953; artifact SHA-256: 5d6f920c6c04928bff85c8eef5b627315d0ccd110772657a04bc55150649f9d5
- Code revision: d76ea352972029f62d514c5f42108e0ccac0aaba
- Source: 108 LiteFinance XAUUSD_l M1 files, 3,211,071 unique rows; 11 identical cross-month duplicates removed; zero conflicting duplicate groups.

## Coverage
- 17 signal families, four timeframes (M1/M5/M15/H1), three forward horizons (5/10/20 observed bars), two splits (DEV/VAL): 408 metric rows.
- 204 DEV screen rows; 54 simple DEV-only positive-mean flags using at least 100 events. This is only a triage flag, not statistical acceptance.
- M5/M15/H1 aggregation keeps only complete buckets containing the expected observed M1 rows; no synthetic or forward-filled bars.
- 2025+ lockbox was not used.

## Descriptive observations
- Among DEV-flagged candidates, the largest descriptive VAL means included H1 CHoCH proxy at 5 bars (+0.000347), H1 displacement-FVG at 5 bars (+0.000216), H1 pin-bar at 20 bars (+0.000205), H1 engulfing at 20 bars (+0.000176), and H1 support/resistance retest at 20 bars (+0.000173).
- These values are small signed forward returns and events overlap. They are not portfolio PnL, do not include execution costs or stop/target path, and cannot be interpreted as a trading edge.

## Verdict
COMPLETED_SCREEN_ONLY — NOT_APPROVED. This screen is for hypothesis triage. The 17-family portfolio execution batch is tracked separately as PA-PA-BATCH-EXP0002. Costs, news exclusions, multiple-testing correction, nested walk-forward and lockbox validation remain outstanding.
