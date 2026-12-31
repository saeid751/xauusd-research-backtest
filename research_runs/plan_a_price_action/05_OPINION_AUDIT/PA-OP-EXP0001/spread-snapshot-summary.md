# Supplemental fixed-spread sensitivity

- LiteFinance-only universe: 333 hypotheses (300 existing + 33 supplemental).
- Excludes 21 external Dukascopy Volman 70-tick hypotheses.
- 26 points is a user-supplied snapshot; 62 points is the archive p95 stress value.
- Fixed one-spread-per-round-trip approximation; not tick-accurate; swap=0.

## 26-point scenario
- DEV net simple flags: 0/333.
- DEV net Holm-significant: 0/333.
- VAL net-positive descriptive variants: 41/333.

## 62-point scenario
- DEV net simple flags: 0/333.
- DEV net Holm-significant: 0/333.
- VAL net-positive descriptive variants: 16/333.

