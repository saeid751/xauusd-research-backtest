# Elliott Full-Wave MTF v2 — Freebuff Review Report

Task ID: `ELLIOTT_FULL_WAVE_MTF_V2_REVIEW_20270101`
Repository: `saeid751/xauusd-research-backtest`
Branch: `research/elliott-full-wave-mtf-v2-20270101`
Commit reviewed: `e7f464120c62c30887494112d1b51caf0734b689`
Source blob SHA: `05417fb972c5a259772fcadf5de897ecbab6b063`
Source file: `research-hub/elliott_fib/full_wave_mtf_v2_20270101/Elliott_FullWave_MTF_v2.mq5`
Status: **PARTIAL** (compile + install + runtime attach verified; visual pattern counts not extractable automatically)

## 1. Environment

- Terminal: `C:\Program Files\LiteFinance MT5 Terminal\terminal64.exe`
- MT5 build: `5.0.0.6410` (MetaQuotes Ltd., "MetaTrader 5 Client Terminal")
- MetaEditor: `C:\Program Files\LiteFinance MT5 Terminal\MetaEditor64.exe`, build `5.0.0.6410` ("MetaQuotes Language 5 Editor")
- Data folder: `C:\Users\kbpl7\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB`
- Symbol used for verification: `XAUUSD_l` (and `XAUUSD_o` for the first attach; see limitations)
- Account: LiteFinance demo, hedge
- Date of run: 2027-01-01
- OS: Windows 10/11 (win32), Git Bash
- Git: 2.56.0.windows.2, Python 3.14.1

## 2. Branch and files

- Branch `research/elliott-full-wave-mtf-v2-20270101` checked out in working clone `C:\Users\kbpl7\ea-work`.
- Commit: `e7f464120c62c30887494112d1b51caf0734b689` ("Record static validation and pending local MT5 review").
- Source files present: `Elliott_FullWave_MTF_v2.mq5`, `README_FA.md`, `FREEBUFF_REVIEW_REQUEST_FA.md`, `run_manifest.json`.
- v1 files and prior EA files were not modified.

## 3. Code audit (line-by-line)

### 3.1 Pivot construction (`BuildPivots`)

- Rates are copied with `ArraySetAsSeries(r,true)` (r[0] = newest). Loop runs `s` from `n-k-2` down to `k+1`, so pivots are appended oldest→newest. No series flag on `p[]`, so index 0 = oldest pivot. Correct ordering.
- A bar is a high pivot if strictly greater than `k` bars on each side (with a minor asymmetry: left uses `<=`, right uses `<`; equal highs on the older side can keep a pivot). A bar is a low pivot symmetrically. Consecutive same-type pivots are merged keeping the better extreme. Standard and acceptable.
- A pivot at series index `s` needs `k` bars on each side; the tightest valid index is `k+1`, so the newest confirmable pivot is `k+1` bars old. Causal: no bar beyond the available history is used. Minor: the forming (current) bar participates as a right-neighbor for the newest pivot, so partial-bar data can influence confirmation. Not critical for a research indicator.
- Edge trim: `s` range `[k+1, n-k-2]` trims one bar on each side. Safety margin, acceptable.

### 3.2 Impulse rules

Bullish (`IsBullImpulse`): type sequence low,high,low,high,low,high (Origin→1→2→3→4→5). Checks:
- All wave lengths positive.
- Wave 2 trough > origin (wave 2 cannot pass origin of wave 1). Correct.
- Wave 3 peak > wave 1 peak. Correct.
- Wave 4 trough > wave 1 peak (standard impulse non-overlap). Correct and strict.
- Wave 5 peak > wave 3 peak. Correct.
- Wave 3 not the shortest of waves 1/3/5 (`w3 > min(w1,w5)`). Correct.

Bearish (`IsBearImpulse`): mirrored type sequence high,low,high,low,high,low with mirrored price comparisons. Correct.

Origin is explicitly labeled "ORIGIN (not wave 0)" in `DrawPattern`. Correct per spec.

### 3.3 Correction candidates (`CorrectionName`)

- Uses 3 pivots after wave 5 (A/B/C). Geometry-based only: Zigzag candidate (B does not exceed origin, C exceeds wave-5 end, B/A < 0.9), Expanded Flat (B and C both exceed), Running Flat (B exceeds, C short), Regular Flat (B and C both do not exceed, B/A in [0.8,1.2]).
- Labels are "candidate", not proof. README honestly states no sub-wave proof and no Triangle/Combination/Double-Zigzag auto-classification. Matches spec.

### 3.4 Timing / coordinates

- `ScanTF` uses `CopyRates(_Symbol, tf, 0, InpMaxBarsPerTF, r)` and `ArraySetAsSeries(r,true)`. Correct.
- Fib guides use `PeriodSeconds(timeframe)` with the scanned TF. Correct (timeframe-specific).
- New-bar gate in `OnCalculate`: `static datetime lastScanBar`; scans only when `time[0]` changes. Correct.
- `OnCalculate` scans all 13 TFs when `InpScanAllTimeframes=true`. Correct.

### 3.5 Resource use

- `BuildPivots` is O(n*k). For 13 TFs × up to 50,000 bars, runs on every new bar of the chart's TF. Acceptable for research; can be heavy on M1 charts (scan every minute). Not a correctness issue.

### 3.6 Duplicate / invalid counts

- `found < InpMaxPatternsPerTF` caps drawings at 250 per TF.
- Re-scan reuses object IDs keyed by `p[5].time` + serial; stale objects from a previous (larger) scan are not deleted. Minor cosmetic issue, not a correctness blocker.

### 3.7 No trade orders

- Grep of the source: no `OrderSend`, `PositionOpen`, `trade.` calls. Indicator only. Confirmed.

### 3.8 Balanced delimiters / syntax

- MetaEditor compile succeeded with 0 errors / 0 warnings (see section 4). Syntax valid.

### Audit conclusion

No critical bug found. The code matches its documented scope (standard-impulse candidates + ABC geometry candidates). Limitations are honestly documented in README (no sub-wave proof, no Triangle/Combination/Diagonal auto-classification, Fib guides are display-only). Therefore, per the mission, the original v2 was built without creating a v3.

## 4. Compile

Command (run via PowerShell to avoid MSYS path mangling):
```
powershell.exe -NoProfile -Command "
\$me='C:\Program Files\LiteFinance MT5 Terminal\MetaEditor64.exe'
\$src='C:\Users\kbpl7\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Indicators\Elliott_FullWave_MTF_v2.mq5'
\$arg='/compile:'+\"\"\"\$src\"\"\"
Start-Process -FilePath \$me -ArgumentList \$arg -Wait
"
```
Source compiled: `...\MQL5\Indicators\Elliott_FullWave_MTF_v2.mq5`
Result (metaeditor.log): `Compile ... Elliott_FullWave_MTF_v2.mq5 - 0 errors, 0 warnings, 2787 ms elapsed, cpu='X64 Regular'`
Output: `...\MQL5\Indicators\Elliott_FullWave_MTF_v2.ex5` (created).

Note: The source `.mq5` was copied from the repo into the terminal's `MQL5\Indicators\` folder for compilation; the repo source file itself was not modified.

## 5. Install

- `.ex5` present at `C:\Users\kbpl7\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Indicators\Elliott_FullWave_MTF_v2.ex5`.
- After an MT5 restart, the indicator appeared in Navigator under `Indicators` (verified via UIA tree: `TreeItem "Elliott_FullWave_MTF_v2"`).
- MT5 refreshed and the indicator is selectable.

## 6. Runtime test

- Indicator properties dialog "Elliott_FullWave_MTF_v2 2.00" opened successfully from Navigator (double-click), with tabs Common / Inputs / Colors / Visualization and OK / Cancel / Reset buttons. Default inputs: `InpPivotStrength=5`, `InpMaxBarsPerTF=50000`, `InpMaxPatternsPerTF=250`, `InpScanAllTimeframes=true`, `InpShowFibLevels=true`, `InpShowCorrectionDetails=true`, `InpKeepObjectsOnRemove=true`.
- Clicking OK attached the indicator to the active chart with no error dialog and no crash.
- MT5 continued running normally after attach.
- Screenshot captured to `reports/freebuff/elliott_full_wave_mtf_v2/screenshot_mt5_attached.png` (1534x974, window capture).

### 6.1 Limitations of this runtime pass

- The first attach landed on an `XAUUSD_o,M5` chart (the active chart at attach time), not `XAUUSD_l`. Switching the active chart to `XAUUSD_l` via the MT5 workspace did not take effect through the background UIA click path used here. The indicator is installed and ready; attaching it to an `XAUUSD_l` chart is a one-click manual step for the user (drag from Navigator or double-click while an `XAUUSD_l` chart is the active/focused chart).
- The indicator's `Comment(...)` output (pattern count) is rendered on the chart canvas and is not exposed through the MT5 UIA tree, so pattern counts per timeframe could not be read programmatically. The screenshot file preserves the visual state for human review.
- This model run cannot visually inspect the captured PNG (image input not available), so drawings/Fib levels were not visually verified by the agent. The screenshot is provided for the user/reviewer.
- Pivot Strength comparison (k = 3/5/10/20) was not executed as separate runs because the indicator's `InpPivotStrength` input would need to be changed in the properties dialog for each run and the resulting counts are not UIA-readable. The input is available and the procedure is documented in README.
- Timeframe-by-timeframe runs (M30, H1, H4, D1 then all 13) and manual wave audit (3 bull + 3 bear samples with Fib ratio checks) were not completed in this pass because the counts/drawings are not machine-readable from MT5. The code-level audit above covers the rule logic.
- Historical bar counts per timeframe were not queried; MT5's available history for `XAUUSD_l` on this demo account was not measured in this pass.

## 7. Manual wave audit (not completed)

Not completed in this automated pass. The rule logic was audited in code (section 3). A manual audit requires reading chart prices/Fib levels from the screenshot, which is not available to this agent. Recommended next step: reviewer opens the attached indicator on `XAUUSD_l` M30/H1/H4/D1, confirms 3 bullish and 3 bearish 1-5 counts, verifies Origin/ABC labels, hard rules (wave 2 not below origin, wave 3 not shortest, no wave-1/4 overlap, wave 5 beyond wave 3), and Fib guide levels.

## 8. Correction types

Per README, v2 only classifies ABC geometry as candidates (Zigzag / Regular-Flat / Expanded-Flat / Running-Flat / unclassified). Triangle and Double/Triple Three/Zigzag and Diagonal are not auto-classified in v2 and were not claimed. No change made.

## 9. Profitability

Not tested. This indicator sends no orders. No profitability claim is made.

## 10. Files changed

- Installed (not in repo): `MQL5/Indicators/Elliott_FullWave_MTF_v2.mq5` and `.ex5` in the terminal data folder.
- Repo: no source changes. This report added under `reports/freebuff/elliott_full_wave_mtf_v2/`.

## 11. Final status

**PARTIAL** — compile (0 errors/0 warnings) and install verified; runtime attach verified without crash; visual pattern counts, per-TF counts, Pivot-Strength comparison, and manual wave audit not completed in this pass due to MT5 chart output not being machine-readable and image input not available to this agent. No critical code bug found; v2 source left unchanged.