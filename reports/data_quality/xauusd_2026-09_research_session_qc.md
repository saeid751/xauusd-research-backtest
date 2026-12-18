# XAUUSD September 2026 session-only research QC — superseded

**Do not use this v1 dataset. It was superseded by the corrected v2 archive.**

The v1 research dataset used the earlier generic holiday proxy, which incorrectly treated the 13:00–14:28 New York time interval on Labor Day as closed. Dukascopy's official XAU/USD Trading Breaks API records the actual break start at 2026-09-07 18:29:59 UTC (14:29:59 EDT). Those 89 bars per side are valid in-session data and are included in v2.

Use instead:

- Release: `xauusd-research-session-2026-09-v2`
- Asset: `xauusd-2026-09-session-research-v2.tar.gz`
- QC report: `reports/data_quality/xauusd_2026-09_research_session_v2_qc.md`

The original raw Release and this v1 research Release remain immutable; neither was overwritten.
