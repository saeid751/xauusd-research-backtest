# M02 — Classical Candle Price Action Contract v0.1

Frozen hypotheses:
- Bull/bear engulfing: current candle reverses prior candle and current body fully covers prior body.
- Inside-bar breakout: bar i-1 is strictly inside mother bar i-2; bar i closes beyond mother high/low.

Signal is confirmed at current close; event entry is next observed bar open. Forward horizons are 5/10/20 observed bars and cannot cross DEV/VAL boundaries.

Engulfing and inside-bar results remain separate. Overlapping events are not independent. Event returns are not a portfolio result; no costs, SL/TP path or multiple-testing correction are included.
