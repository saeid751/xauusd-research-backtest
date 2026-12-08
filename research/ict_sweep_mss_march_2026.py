#!/usr/bin/env python3
"""March 2026 XAUUSD M1 liquidity sweep -> micro-MSS research baseline.

Reads the same immutable Git blobs as ict_fvg_march_2026.py. No downloads.
A micro-MSS is explicitly defined as a close beyond the prior five-bar range.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from research.ict_fvg_march_2026 import load_data, calculate_atr  # noqa: E402

LOOKBACK = 20
MSS_LOOKBACK = 5
MSS_MAX_BARS = 10
STOP_ATR_BUFFER = 0.25
MIN_RISK_ATR = 0.5
MAX_RISK_ATR = 2.0
REWARD_R = 2.0


def exit_check(pos: dict, i: int, d: dict[str, list]) -> dict | None:
    if pos["side"] == "LONG":
        op = d["bid_open"][i]
        if op <= pos["stop"]:
            price, reason = op, "SL_GAP"
        elif op >= pos["target"]:
            price, reason = op, "TP_GAP"
        else:
            sl, tp = d["bid_low"][i] <= pos["stop"], d["bid_high"][i] >= pos["target"]
            if not (sl or tp):
                return None
            price, reason = (pos["stop"], "SL") if sl else (pos["target"], "TP")
        pnl = price - pos["entry"]
    else:
        op = d["ask_open"][i]
        if op >= pos["stop"]:
            price, reason = op, "SL_GAP"
        elif op <= pos["target"]:
            price, reason = op, "TP_GAP"
        else:
            sl, tp = d["ask_high"][i] >= pos["stop"], d["ask_low"][i] <= pos["target"]
            if not (sl or tp):
                return None
            price, reason = (pos["stop"], "SL") if sl else (pos["target"], "TP")
        pnl = pos["entry"] - price
    return {
        "side": pos["side"], "sweep_ts": pos["sweep_ts"],
        "signal_ts": pos["signal_ts"], "entry_ts": d["timestamp"][pos["entry_i"]],
        "exit_ts": d["timestamp"][i], "entry_price": pos["entry"],
        "exit_price": price, "stop": pos["stop"], "target": pos["target"],
        "risk_points": pos["risk"], "pnl_points": pnl,
        "r_multiple": pnl / pos["risk"], "exit_reason": reason,
        "sweep_level": pos["sweep_level"],
    }


def run_sweep_mss(d: dict[str, list]) -> dict:
    n = len(d["timestamp"])
    atr = calculate_atr(d)
    trades: list[dict] = []
    candidate = None
    pending_entry = None
    position = None

    for i in range(LOOKBACK, n):
        if d["timestamp"][i] - d["timestamp"][i - 1] != 60000:
            candidate = None
            pending_entry = None

        if position is not None:
            closed = exit_check(position, i, d)
            if closed is not None:
                trades.append(closed)
                position = None

        if position is None and pending_entry is not None:
            if pending_entry["side"] == "LONG":
                entry = d["ask_open"][i]
                stop = pending_entry["sweep_extreme"] - STOP_ATR_BUFFER * pending_entry["atr"]
                risk = entry - stop
            else:
                entry = d["bid_open"][i]
                stop = pending_entry["sweep_extreme"] + STOP_ATR_BUFFER * pending_entry["atr"]
                risk = stop - entry
            if (MIN_RISK_ATR * pending_entry["atr"] <= risk <=
                    MAX_RISK_ATR * pending_entry["atr"]):
                position = {
                    "side": pending_entry["side"],
                    "sweep_ts": pending_entry["sweep_ts"],
                    "signal_ts": pending_entry["signal_ts"],
                    "entry_i": i, "entry": entry, "stop": stop, "risk": risk,
                    "target": entry + REWARD_R * risk if pending_entry["side"] == "LONG"
                              else entry - REWARD_R * risk,
                    "sweep_level": pending_entry["sweep_level"],
                }
            pending_entry = None
            if position is not None:
                closed = exit_check(position, i, d)
                if closed is not None:
                    trades.append(closed)
                    position = None

        if position is not None:
            continue

        if candidate is not None:
            age = i - candidate["sweep_i"]
            if age > MSS_MAX_BARS:
                candidate = None
            elif age >= 1:
                if candidate["side"] == "LONG" and d["bid_close"][i] > candidate["structure_level"]:
                    pending_entry = {
                        "side": "LONG", "sweep_ts": candidate["sweep_ts"],
                        "signal_ts": d["timestamp"][i],
                        "sweep_extreme": candidate["sweep_extreme"],
                        "sweep_level": candidate["sweep_level"], "atr": candidate["atr"],
                    }
                    candidate = None
                elif candidate["side"] == "SHORT" and d["bid_close"][i] < candidate["structure_level"]:
                    pending_entry = {
                        "side": "SHORT", "sweep_ts": candidate["sweep_ts"],
                        "signal_ts": d["timestamp"][i],
                        "sweep_extreme": candidate["sweep_extreme"],
                        "sweep_level": candidate["sweep_level"], "atr": candidate["atr"],
                    }
                    candidate = None

        if candidate is None and pending_entry is None and atr[i] is not None and atr[i] > 0:
            # Do not let the 20-bar liquidity range straddle a missing M1 bar.
            if d["timestamp"][i] - d["timestamp"][i - LOOKBACK] != LOOKBACK * 60000:
                continue
            prior_low = min(d["bid_low"][i - LOOKBACK:i])
            prior_high = max(d["bid_high"][i - LOOKBACK:i])
            structure_high = max(d["bid_high"][i - MSS_LOOKBACK:i])
            structure_low = min(d["bid_low"][i - MSS_LOOKBACK:i])
            if d["bid_low"][i] < prior_low and d["bid_close"][i] > prior_low:
                candidate = {
                    "side": "LONG", "sweep_i": i, "sweep_ts": d["timestamp"][i],
                    "sweep_extreme": d["bid_low"][i], "sweep_level": prior_low,
                    "structure_level": structure_high, "atr": atr[i],
                }
            elif d["bid_high"][i] > prior_high and d["bid_close"][i] < prior_high:
                candidate = {
                    "side": "SHORT", "sweep_i": i, "sweep_ts": d["timestamp"][i],
                    "sweep_extreme": d["bid_high"][i], "sweep_level": prior_high,
                    "structure_level": structure_low, "atr": atr[i],
                }

    if position is not None:
        i = n - 1
        price = d["bid_close"][i] if position["side"] == "LONG" else d["ask_close"][i]
        pnl = price - position["entry"] if position["side"] == "LONG" else position["entry"] - price
        trades.append({
            "side": position["side"], "sweep_ts": position["sweep_ts"],
            "signal_ts": position["signal_ts"], "entry_ts": d["timestamp"][position["entry_i"]],
            "exit_ts": d["timestamp"][i], "entry_price": position["entry"],
            "exit_price": price, "stop": position["stop"], "target": position["target"],
            "risk_points": position["risk"], "pnl_points": pnl,
            "r_multiple": pnl / position["risk"], "exit_reason": "MONTH_END",
            "sweep_level": position["sweep_level"],
        })

    wins = [t for t in trades if t["pnl_points"] > 0]
    losses = [t for t in trades if t["pnl_points"] < 0]
    gw = sum(t["pnl_points"] for t in wins)
    gl = -sum(t["pnl_points"] for t in losses)
    equity = peak = max_dd = 0.0
    for t in trades:
        equity += t["pnl_points"]
        peak = max(peak, equity)
        max_dd = max(max_dd, peak - equity)
    total_r = sum(t["r_multiple"] for t in trades)
    return {
        "strategy": "20-bar liquidity sweep -> 5-bar micro-MSS -> next-M1-open entry",
        "parameters": {
            "liquidity_lookback_bars": LOOKBACK, "mss_structure_lookback_bars": MSS_LOOKBACK,
            "maximum_mss_delay_bars": MSS_MAX_BARS, "stop_buffer_atr": STOP_ATR_BUFFER,
            "risk_filter_atr": [MIN_RISK_ATR, MAX_RISK_ATR], "reward_r": REWARD_R,
        },
        "summary": {
            "trades": len(trades), "wins": len(wins), "losses": len(losses),
            "win_rate_pct": 100 * len(wins) / len(trades) if trades else 0.0,
            "gross_pnl_points": sum(t["pnl_points"] for t in trades),
            "profit_factor": gw / gl if gl else None,
            "expectancy_r": total_r / len(trades) if trades else 0.0,
            "total_r": total_r, "max_drawdown_points": max_dd,
            "long_trades": sum(t["side"] == "LONG" for t in trades),
            "short_trades": sum(t["side"] == "SHORT" for t in trades),
            "tp_exits": sum(t["exit_reason"].startswith("TP") for t in trades),
            "sl_exits": sum(t["exit_reason"].startswith("SL") for t in trades),
            "gap_exits": sum(t["exit_reason"].endswith("_GAP") for t in trades),
        },
        "trades": trades,
    }


def main() -> int:
    data = load_data()
    result = run_sweep_mss(data)
    report = {
        "instrument": "XAUUSD", "timeframe": "M1", "period": "2026-03",
        "data_rows": len(data["timestamp"]),
        "bid_sha256": data["bid_sha256"], "ask_sha256": data["ask_sha256"],
        "execution": {
            "long_entry": "next M1 Ask open after MSS confirmation",
            "short_entry": "next M1 Bid open after MSS confirmation",
            "long_exit": "Bid", "short_exit": "Ask",
            "ambiguous_intrabar": "SL first", "gap_exit": "opening executable quote",
            "slippage_commission_swap": "not modelled",
        },
        "result": result,
    }
    out = ROOT / "ict_sweep_mss_march_2026_report.json"
    out.write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(json.dumps({"data_rows": len(data["timestamp"]), **result["summary"]}, indent=2))
    print(f"REPORT={out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
