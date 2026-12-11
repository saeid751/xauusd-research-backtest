# Manifest vs final audit consistency

New per-month manifests (generated read-only from existing files) agree with each month's
final `audit.json` on row counts and on the July/October gap explanation.

| month | manifest M1 | audit M1 | manifest M5 | audit M5 | audit UNEXPECTED | manifest trailing (half-open) | class | M5 OHLC mismatch |
|---|---:|---:|---:|---:|---:|---:|---|---:|
| 2026-03 | 30,479 | 30,479 | 6,093 | 6,093 | 0 | 1 | month_boundary_1min | 0 |
| 2026-04 | 28,979 | 28,979 | 5,794 | 5,794 | 0 | 1 | month_boundary_1min | 0 |
| 2026-05 | 28,829 | 28,829 | 5,764 | 5,764 | 0 | 1 | month_boundary_1min | 0 |
| 2026-06 | 30,119 | 30,119 | 6,023 | 6,023 | 0 | 1 | month_boundary_1min | 0 |
| 2026-07 | 31,379 | 31,379 | 6,275 | 6,275 | **180** | **181** | weekend_closure | 0 |
| 2026-08 | 29,100 | 29,100 | 5,820 | 5,820 | 0 | 1 | month_boundary_1min | 0 |
| 2026-09 | 30,209 | 30,209 | 6,040 | 6,040 | 0 | 1 | month_boundary_1min | 0 |
| 2026-10 | 30,240 | 30,240 | 6,048 | 6,048 | **1,620** | **1,621** | weekend_closure | 0 |
| 2026-11 | 28,755 | 28,755 | 5,751 | 5,751 | 0 | 1 | month_boundary_1min | 0 |

For 2026-07 and 2026-10 the audit's `UNEXPECTED` equals the trailing weekend closure
exactly (180 and 1,620 minutes). The manifest states the same interval with one extra minute
because it measures from the last bar to the month cap; half-open it is 180 / 1,620.
Conclusion: the new manifests are **compatible** with the final audit; `partial_bars = []`
and `m5_crosscheck.material_mismatches = 0` in both.
