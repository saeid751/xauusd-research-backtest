# 2003–2009 exact-hour gap reconciliation — corrected

**Result: all 44 exact BI5 hours were downloaded and decoded; zero ticks occur inside the actual missing intervals. No repair overlay is valid.**

- The reconciled gap inventory uses `from/after_ts` as the last **present** M1 candle and `to/before_ts` as the next **present** candle. Therefore the missing interval is `(from, to)`: it starts one minute after `from` and ends at `to` (exclusive).
- The first probe incorrectly treated `from` as the start of the missing interval. It counted the last existing candle's ticks as missing-minute ticks and generated an invalid 88-row overlay. The builder's non-overwrite guard correctly rejected the overlay because its timestamps already existed in the raw M1 files.
- Corrected probe: 44/44 exact tick files decoded, 44/44 actual missing intervals contain zero ticks, 59 expected-open missing minutes per side remain source-confirmed no-tick, zero valid overlay rows.
- The invalid CSV remains only as an audit artifact in the Deepnote report directory, paired with an explicit invalidation JSON. It must not be applied or committed.
- No raw file was changed and no candle was inserted.

The corrected machine-readable report records each BI5 payload SHA-256, byte count, record count, first/last tick, and actual missing interval. The 2003-10 raw BID/ASK files were also read from Kaggle shard part-01; their manifest hashes matched, and the builder correctly refused to overwrite the three boundary timestamps mistakenly included in the invalid overlay.

**Handling:** keep these 59 minutes per side as source-confirmed no-tick gaps; do not forward-fill. Continue with the separate 2019-03 Friday 20:59 UTC boundary gaps next.
