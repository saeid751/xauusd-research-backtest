# M15 — Naked Forex M5 signal variant (EXP0003)

- Workflow: https://github.com/saeid751/xauusd-research-backtest/actions/runs/52845075837
- Artifact: `18279228097`; ZIP SHA-256 `bd73ea32f9e4fcb3362f25f14fe2ae0bb9d9f8008b616280e02f09fa24a21eb5`.
- Source: LiteFinance XAUUSD_l M1, SHA-256 `adc3c7d8472d7042019e5369db3e1696d3ba2bdd16ee04fbb5d0ae473a84ddb5`; 108 months, 3,211,071 unique rows after 11 identical copies removed.
- M5 signals / M1 BID execution; six namespaced families (naked_m5_*) × 3 targets = 18 hypotheses; namespacing prevents these M5 tests being merged with same-named H1 tests. 4,997 portfolio trades summed across targets/splits; zero execution QA violations.
- DEV screen: 4 simple flags (Wammies/Moolahs 2R/3R, Last Kiss 1R/2R), but all Holm-adjusted p=1.0000; no Romano–Wolf survivors.
- CSCV PBO=0.5119, above the 0.25 ceiling. Highest DSR=0.1920 (Wammies/Moolahs 2R), far below 0.95.
- Wammies/Moolahs 2R DEV n=557, +0.061R, PF1.094; Last Kiss 2R DEV n=315, +0.019R, PF1.029. Neither meets the PF/expectancy gates.
- VAL descriptive leaders are small samples: Kangaroo Tail n=45 with +0.133R to +0.156R, Wammies/Moolahs 3R n=161 +0.143R, Last Kiss 2R n=122 +0.082R. No candidate meets OOS trade count or global inference gates.
- Big Belt generated zero signals in this M5 proxy. Separate H1 EXP0002 produced two signals but zero fills. This is a zero-fill result, not a negative profitability test.
- No Naked Forex setup is approved. BID-only zero-spread, no Ask/cost/news, lockbox untouched.
