#!/usr/bin/env python3
"""March 2026 XAUUSD M1 bullish/bearish FVG limit-retest research baseline.

Reads immutable Bid/Ask CSV blobs from Git history; never downloads market data.
Rules are deliberately explicit and conservative. This is a one-month pipeline
smoke test, not a validated trading strategy.
"""
from __future__ import annotations

import csv
import hashlib
import io
import json
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BID_BLOB = "3185078ad4b7d03b720b011288ff3f52c4461b7d"
ASK_BLOB = "9ebeb4d37fb2c6a240828fb9c10be86a02b5c919"
BID_SHA256 = "bc499555376aa84cd6974e5edd58e2f3633905c6d33ac2818fcf6d42ef09821b"
ASK_SHA256 = "cd282df28af3d3402ad609b3a2886310dfa4a5b2fcf11549c37a6555a24330bc"
ATR_PERIOD = 14
MIN_FVG_GAP = 0.5
SETUP_EXPIRY_BARS = 60
STOP_ATR_BUFFER = 0.25
MIN_RISK_ATR = 0.5
MAX_RISK_ATR = 2.0
REWARD_R = 2.0


def read_blob(blob: str) -> str:
    p = subprocess.run(
        ["git", "cat-file", "-p", blob], cwd=ROOT,
        text=True, capture_output=True, check=True,
    )
    return p.stdout


def parse_csv(raw: str) -> dict[int, dict[str, float]]:
    out: dict[int, dict[str, float]] = {}
    for row in csv.DictReader(io.StringIO(raw)):
        ts = int(row["timestamp"])
        out[ts] = {k: float(row[k]) for k in ("open", "high", "low", "close")}
    return out


def load_data() -> dict[str, list]:
    bid_raw, ask_raw = read_blob(BID_BLOB), read_blob(ASK_BLOB)
    for label, raw, expected in (
        ("Bid", bid_raw, BID_SHA256), ("Ask", ask_raw, ASK_SHA256)
    ):
        actual = hashlib.sha256(raw.encode()).hexdigest()
        if actual != expected:
            raise RuntimeError(f"{label} SHA-256 mismatch: {actual} != {expected}")
    bid, ask = parse_csv(bid_raw), parse_csv(ask_raw)
    if set(bid) != set(ask):
        raise RuntimeError(
            f"Bid/Ask timestamp mismatch: bid_only={len(set(bid)-set(ask))}, "
            f"ask_only={len(set(ask)-set(bid))}"
        )
    ts = sorted(bid)
    if len(ts) != 38220:
        raise RuntimeError(f"Unexpected common M1 row count: {len(ts)}")
    fields = ("open", "high", "low", "close")
    result = {"timestamp": ts}
    for side, source in (("bid", bid), ("ask", ask)):
        for field in fields:
            result[f"{side}_{field}"] = [source[t][field] for t in ts]
    result["bid_sha256"] = BID_SHA256
    result["ask_sha256"] = ASK_SHA256
    return result


def calculate_atr(data: dict[str, list], period: int = ATR_PERIOD) -> list[float | None]:
    highs, lows, closes = data["bid_high"], data["bid_low"], data["bid_close"]
    tr: list[float] = []
    for i in range(len(closes)):
        if i == 0:
            tr.append(highs[i] - lows[i])
        else:
            tr.append(max(
                highs[i] - lows[i],
                abs(highs[i] - closes[i - 1]),
                abs(lows[i] - closes[i - 1]),
            ))
    atr: list[float | None] = [None] * len(tr)
    for i in range(period - 1, len(tr)):
        atr[i] = sum(tr[i - period + 1:i + 1]) / period
    return atr


def _exit_check(position: dict, i: int, data: dict[str, list]) -> dict | None:
    if position["side"] == "LONG":
        op = data["bid_open"][i]
        # A stop/target crossed by the opening quote fills at the opening quote,
        # not at the stale level (gap-aware execution).
        if op <= position["stop"]:
            price, reason = op, "SL_GAP"
        elif op >= position["target"]:
            price, reason = op, "TP_GAP"
        else:
            sl_hit = data["bid_low"][i] <= position["stop"]
            tp_hit = data["bid_high"][i] >= position["target"]
            if not (sl_hit or tp_hit):
                return None
            price = position["stop"] if sl_hit else position["target"]
            reason = "SL" if sl_hit else "TP"
        pnl = price - position["entry"]
    else:
        op = data["ask_open"][i]
        if op >= position["stop"]:
            price, reason = op, "SL_GAP"
        elif op <= position["target"]:
            price, reason = op, "TP_GAP"
        else:
            sl_hit = data["ask_high"][i] >= position["stop"]
            tp_hit = data["ask_low"][i] <= position["target"]
            if not (sl_hit or tp_hit):
                return None
            price = position["stop"] if sl_hit else position["target"]
            reason = "SL" if sl_hit else "TP"
        pnl = position["entry"] - price
    return {
        "side": position["side"],
        "signal_ts": position["signal_ts"],
        "entry_ts": data["timestamp"][position["entry_i"]],
        "exit_ts": data["timestamp"][i],
        "entry_price": position["entry"],
        "exit_price": price,
        "stop": position["stop"],
        "target": position["target"],
        "risk_points": position["risk"],
        "pnl_points": pnl,
        "r_multiple": pnl / position["risk"],
        "exit_reason": reason,
        "fvg_gap": position["fvg_gap"],
    }


def run_fvg_retest(data: dict[str, list]) -> dict:
    n = len(data["timestamp"])
    atr = calculate_atr(data)
    trades: list[dict] = []
    setup: dict | None = None
    position: dict | None = None

    for i in range(2, n):
        # A pending intraday FVG setup is invalidated across any missing M1 bar
        # (weekend/session closure or archive gap). Open positions remain active.
        if data["timestamp"][i] - data["timestamp"][i - 1] != 60000:
            setup = None

        # Manage an existing position first. All exits use executable opposite-side quotes.
        if position is not None:
            closed = _exit_check(position, i, data)
            if closed is not None:
                trades.append(closed)
                position = None

        # A setup is eligible only after its third candle has closed.
        if position is None and setup is not None:
            if i - setup["formed_i"] > SETUP_EXPIRY_BARS:
                setup = None
            else:
                level = setup["entry_level"]
                if setup["side"] == "LONG":
                    op, lo = data["ask_open"][i], data["ask_low"][i]
                    touched = lo <= level
                    fill = min(op, level) if touched else None
                    stop = setup["zone_low"] - STOP_ATR_BUFFER * setup["atr"]
                    if fill is not None:
                        risk = fill - stop
                        valid = MIN_RISK_ATR * setup["atr"] <= risk <= MAX_RISK_ATR * setup["atr"]
                        if valid:
                            position = {
                                "side": "LONG", "signal_ts": setup["signal_ts"],
                                "entry_i": i, "entry": fill, "stop": stop,
                                "target": fill + REWARD_R * risk, "risk": risk,
                                "fvg_gap": setup["gap"],
                            }
                        setup = None
                else:
                    op, hi = data["bid_open"][i], data["bid_high"][i]
                    touched = hi >= level
                    fill = max(op, level) if touched else None
                    stop = setup["zone_high"] + STOP_ATR_BUFFER * setup["atr"]
                    if fill is not None:
                        risk = stop - fill
                        valid = MIN_RISK_ATR * setup["atr"] <= risk <= MAX_RISK_ATR * setup["atr"]
                        if valid:
                            position = {
                                "side": "SHORT", "signal_ts": setup["signal_ts"],
                                "entry_i": i, "entry": fill, "stop": stop,
                                "target": fill - REWARD_R * risk, "risk": risk,
                                "fvg_gap": setup["gap"],
                            }
                        setup = None

        # If a limit fills on this bar, evaluate same-bar stop/target conservatively.
        if position is not None and position["entry_i"] == i:
            closed = _exit_check(position, i, data)
            if closed is not None:
                trades.append(closed)
                position = None

        # Detect a new 3-candle FVG only when flat and no unexpired setup exists.
        consecutive_three_bars = data["timestamp"][i] - data["timestamp"][i - 2] == 120000
        if position is None and setup is None and consecutive_three_bars and atr[i] is not None and atr[i] > 0:
            bull_gap = data["bid_low"][i] - data["bid_high"][i - 2]
            bear_gap = data["bid_low"][i - 2] - data["bid_high"][i]
            if bull_gap >= MIN_FVG_GAP:
                setup = {
                    "side": "LONG", "formed_i": i, "signal_ts": data["timestamp"][i],
                    "zone_low": data["bid_high"][i - 2],
                    "zone_high": data["bid_low"][i],
                    "entry_level": (data["bid_high"][i - 2] + data["bid_low"][i]) / 2,
                    "gap": bull_gap, "atr": atr[i],
                }
            elif bear_gap >= MIN_FVG_GAP:
                setup = {
                    "side": "SHORT", "formed_i": i, "signal_ts": data["timestamp"][i],
                    "zone_low": data["bid_high"][i],
                    "zone_high": data["bid_low"][i - 2],
                    "entry_level": (data["bid_high"][i] + data["bid_low"][i - 2]) / 2,
                    "gap": bear_gap, "atr": atr[i],
                }

    if position is not None:
        i = n - 1
        if position["side"] == "LONG":
            exit_price = data["bid_close"][i]
            pnl = exit_price - position["entry"]
        else:
            exit_price = data["ask_close"][i]
            pnl = position["entry"] - exit_price
        trades.append({
            "side": position["side"], "signal_ts": position["signal_ts"],
            "entry_ts": data["timestamp"][position["entry_i"]],
            "exit_ts": data["timestamp"][i], "entry_price": position["entry"],
            "exit_price": exit_price, "stop": position["stop"],
            "target": position["target"], "risk_points": position["risk"],
            "pnl_points": pnl, "r_multiple": pnl / position["risk"],
            "exit_reason": "MONTH_END", "fvg_gap": position["fvg_gap"],
        })

    wins = [t for t in trades if t["pnl_points"] > 0]
    losses = [t for t in trades if t["pnl_points"] < 0]
    gross_win = sum(t["pnl_points"] for t in wins)
    gross_loss = -sum(t["pnl_points"] for t in losses)
    equity = peak = max_dd = 0.0
    for t in trades:
        equity += t["pnl_points"]
        peak = max(peak, equity)
        max_dd = max(max_dd, peak - equity)
    total_r = sum(t["r_multiple"] for t in trades)
    return {
        "strategy": "3-candle FVG midpoint limit retest",
        "parameters": {
            "atr_period": ATR_PERIOD, "minimum_fvg_gap_points": MIN_FVG_GAP,
            "setup_expiry_bars": SETUP_EXPIRY_BARS,
            "stop_buffer_atr": STOP_ATR_BUFFER,
            "risk_filter_atr": [MIN_RISK_ATR, MAX_RISK_ATR],
            "reward_r": REWARD_R,
        },
        "summary": {
            "trades": len(trades), "wins": len(wins), "losses": len(losses),
            "win_rate_pct": 100 * len(wins) / len(trades) if trades else 0.0,
            "gross_pnl_points": sum(t["pnl_points"] for t in trades),
            "profit_factor": gross_win / gross_loss if gross_loss else None,
            "expectancy_r": total_r / len(trades) if trades else 0.0,
            "total_r": total_r, "max_drawdown_points": max_dd,
            "long_trades": sum(t["side"] == "LONG" for t in trades),
            "short_trades": sum(t["side"] == "SHORT" for t in trades),
            "tp_exits": sum(t["exit_reason"].startswith("TP") for t in trades),
            "sl_exits": sum(t["exit_reason"].startswith("SL") for t in trades),
            "gap_exits": sum(t["exit_reason"].endswith("_GAP") for t in trades),
            "month_end_exits": sum(t["exit_reason"] == "MONTH_END" for t in trades),
        },
        "trades": trades,
    }


def main() -> int:
    data = load_data()
    result = run_fvg_retest(data)
    report = {
        "instrument": "XAUUSD", "timeframe": "M1", "period": "2026-03",
        "source": "Dukascopy Bid/Ask CSV Git blobs (read-only)",
        "rows_per_side": len(data["timestamp"]),
        "first_timestamp_ms": data["timestamp"][0],
        "last_timestamp_ms": data["timestamp"][-1],
        "bid_sha256": data["bid_sha256"], "ask_sha256": data["ask_sha256"],
        "execution": {
            "long_entry": "Ask limit; long exits at Bid",
            "short_entry": "Bid limit; short exits at Ask",
            "intrabar_ambiguity": "SL first when SL and TP are both touched in one M1 bar",
            "slippage_commission_swap": "not modelled",
            "position_limit": 1,
        },
        "result": result,
    }
    out = ROOT / "ict_fvg_march_2026_report.json"
    out.write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(json.dumps({"data_rows": len(data["timestamp"]), **result["summary"]}, indent=2))
    print(f"REPORT={out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
