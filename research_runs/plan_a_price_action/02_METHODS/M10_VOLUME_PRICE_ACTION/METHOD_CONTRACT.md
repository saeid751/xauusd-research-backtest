# M10 — Volume Price Analysis

Status: BLOCKED pending source-volume validation.

VPA requires reliable volume/tick-volume fields and stable semantics. The current study pipeline consumes OHLC. Do not infer or fabricate volume. Before testing, verify the archive contains a complete, timestamp-aligned volume field and establish whether it is broker tick volume or exchange volume.
