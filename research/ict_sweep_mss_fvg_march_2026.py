#!/usr/bin/env python3
"""March 2026 XAUUSD sequence test: liquidity sweep -> micro-MSS -> FVG retest.

All three events are ordered and confirmed without lookahead. Reads the same
verified immutable Bid/Ask Git blobs; no network/data download.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from research.ict_fvg_march_2026 import load_data, calculate_atr  # noqa: E402

LIQUIDITY_LOOKBACK = 20
MSS_LOOKBACK = 5
MSS_MAX_DELAY = 10
FVG_MAX_DELAY_AFTER_MSS = 5
FVG_MIN_GAP = 0.5
FVG_RETEST_EXPIRY = 60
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
        "side": pos["side"], "sweep_ts": pos["sweep_ts"], "mss_ts": pos["mss_ts"],
        "fvg_ts": pos["fvg_ts"], "entry_ts": d["timestamp"][pos["entry_i"]],
        "exit_ts": d["timestamp"][i], "entry_price": pos["entry"],
        "exit_price": price, "stop": pos["stop"], "target": pos["target"],
        "risk_points": pos["risk"], "pnl_points": pnl,
        "r_multiple": pnl / pos["risk"], "exit_reason": reason,
        "fvg_gap": pos["fvg_gap"],
    }


def run_sequence(d: dict[str, list]) -> dict:
    n = len(d["timestamp"])
    atr = calculate_atr(d)
    trades: list[dict] = []
    sweep = None
    wait_fvg = None
    setup = None
    position = None

    for i in range(LIQUIDITY_LOOKBACK, n):
        if d["timestamp"][i] - d["timestamp"][i - 1] != 60000:
            sweep = wait_fvg = setup = None

        if position is not None:
            closed = exit_check(position, i, d)
            if closed is not None:
                trades.append(closed)
                position = None

        if position is None and setup is not None:
            if i - setup["formed_i"] > FVG_RETEST_EXPIRY:
                setup = None
            else:
                level = setup["entry_level"]
                if setup["side"] == "LONG" and d["ask_low"][i] <= level:
                    entry = min(d["ask_open"][i], level)
                    stop = setup["sweep_extreme"] - STOP_ATR_BUFFER * setup["atr"]
                    risk = entry - stop
                    if MIN_RISK_ATR * setup["atr"] <= risk <= MAX_RISK_ATR * setup["atr"]:
                        position = {
                            "side": "LONG", "sweep_ts": setup["sweep_ts"],
                            "mss_ts": setup["mss_ts"], "fvg_ts": setup["fvg_ts"],
                            "entry_i": i, "entry": entry, "stop": stop,
                            "target": entry + REWARD_R * risk, "risk": risk,
                            "fvg_gap": setup["gap"],
                        }
                    setup = None
                elif setup["side"] == "SHORT" and d["bid_high"][i] >= level:
                    entry = max(d["bid_open"][i], level)
                    stop = setup["sweep_extreme"] + STOP_ATR_BUFFER * setup["atr"]
                    risk = stop - entry
                    if MIN_RISK_ATR * setup["atr"] <= risk <= MAX_RISK_ATR * setup["atr"]:
                        position = {
                            "side": "SHORT", "sweep_ts": setup["sweep_ts"],
                            "mss_ts": setup["mss_ts"], "fvg_ts": setup["fvg_ts"],
                            "entry_i": i, "entry": entry, "stop": stop,
                            "target": entry - REWARD_R * risk, "risk": risk,
                            "fvg_gap": setup["gap"],
                        }
                    setup = None

        if position is not None and position["entry_i"] == i:
            closed = exit_check(position, i, d)
            if closed is not None:
                trades.append(closed)
                position = None

        if position is not None:
            continue

        # Stage 3: after a confirmed MSS, require a same-direction FVG within 5 bars.
        if wait_fvg is not None and setup is None:
            age = i - wait_fvg["mss_i"]
            if age > FVG_MAX_DELAY_AFTER_MSS:
                wait_fvg = None
            elif age >= 1 and d["timestamp"][i] - d["timestamp"][i - 2] == 120000:
                if wait_fvg["side"] == "LONG":
                    gap = d["bid_low"][i] - d["bid_high"][i - 2]
                    if gap >= FVG_MIN_GAP:
                        setup = {
                            **wait_fvg, "formed_i": i, "fvg_ts": d["timestamp"][i],
                            "zone_low": d["bid_high"][i - 2],
                            "zone_high": d["bid_low"][i],
                            "entry_level": (d["bid_high"][i - 2] + d["bid_low"][i]) / 2,
                            "gap": gap,
                        }
                        wait_fvg = None
                else:
                    gap = d["bid_low"][i - 2] - d["bid_high"][i]
                    if gap >= FVG_MIN_GAP:
                        setup = {
                            **wait_fvg, "formed_i": i, "fvg_ts": d["timestamp"][i],
                            "zone_low": d["bid_high"][i],
                            "zone_high": d["bid_low"][i - 2],
                            "entry_level": (d["bid_high"][i] + d["bid_low"][i - 2]) / 2,
                            "gap": gap,
                        }
                        wait_fvg = None

        # Stage 2: wait for a close beyond the prior five-bar micro-structure.
        if sweep is not None and wait_fvg is None and setup is None:
            age = i - sweep["sweep_i"]
            if age > MSS_MAX_DELAY:
                sweep = None
            elif age >= 1:
                if sweep["side"] == "LONG" and d["bid_close"][i] > sweep["structure_level"]:
                    wait_fvg = {**sweep, "mss_i": i, "mss_ts": d["timestamp"][i]}
                    sweep = None
                elif sweep["side"] == "SHORT" and d["bid_close"][i] < sweep["structure_level"]:
                    wait_fvg = {**sweep, "mss_i": i, "mss_ts": d["timestamp"][i]}
                    sweep = None

        # Stage 1: sweep of the previous 20 consecutive M1 bars and close reclaim.
        if sweep is None and wait_fvg is None and setup is None and atr[i] is not None and atr[i] > 0:
            if d["timestamp"][i] - d["timestamp"][i - LIQUIDITY_LOOKBACK] != LIQUIDITY_LOOKBACK * 60000:
                continue
            prior_low = min(d["bid_low"][i - LIQUIDITY_LOOKBACK:i])
            prior_high = max(d["bid_high"][i - LIQUIDITY_LOOKBACK:i])
            structure_high = max(d["bid_high"][i - MSS_LOOKBACK:i])
            structure_low = min(d["bid_low"][i - MSS_LOOKBACK:i])
            if d["bid_low"][i] < prior_low and d["bid_close"][i] > prior_low:
                sweep = {
                    "side": "LONG", "sweep_i": i, "sweep_ts": d["timestamp"][i],
                    "sweep_extreme": d["bid_low"][i], "sweep_level": prior_low,
                    "structure_level": structure_high, "atr": atr[i],
                }
            elif d["bid_high"][i] > prior_high and d["bid_close"][i] < prior_high:
                sweep = {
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
            "mss_ts": position["mss_ts"], "fvg_ts": position["fvg_ts"],
            "entry_ts": d["timestamp"][position["entry_i"]], "exit_ts": d["timestamp"][i],
            "entry_price": position["entry"], "exit_price": price,
            "stop": position["stop"], "target": position["target"],
            "risk_points": position["risk"], "pnl_points": pnl,
            "r_multiple": pnl / position["risk"], "exit_reason": "MONTH_END",
            "fvg_gap": position["fvg_gap"],
        })

    wins = [t for t in trades if t["pnl_points"] > 0]
    losses = [t for t in trades if t["pnl_points"] < 0]
    gw, gl = sum(t["pnl_points"] for t in wins), -sum(t["pnl_points"] for t in losses)
    equity = peak = max_dd = 0.0
    for t in trades:
        equity += t["pnl_points"]
        peak = max(peak, equity)
        max_dd = max(max_dd, peak - equity)
    total_r = sum(t["r_multiple"] for t in trades)
    return {
        "strategy": "20-bar sweep -> 5-bar micro-MSS -> same-direction FVG -> midpoint retest",
        "parameters": {
            "liquidity_lookback": LIQUIDITY_LOOKBACK, "mss_structure_lookback": MSS_LOOKBACK,
            "mss_max_delay": MSS_MAX_DELAY, "fvg_max_delay_after_mss": FVG_MAX_DELAY_AFTER_MSS,
            "fvg_min_gap_points": FVG_MIN_GAP, "fvg_retest_expiry_bars": FVG_RETEST_EXPIRY,
            "stop_buffer_atr": STOP_ATR_BUFFER, "risk_filter_atr": [MIN_RISK_ATR, MAX_RISK_ATR],
            "reward_r": REWARD_R,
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
    result = run_sequence(data)
    report = {
        "instrument": "XAUUSD", "timeframe": "M1", "period": "2026-03",
        "rows_per_side": len(data["timestamp"]),
        "bid_sha256": data["bid_sha256"], "ask_sha256": data["ask_sha256"],
        "execution": {
            "long_entry": "Ask limit midpoint of FVG on retest",
            "short_entry": "Bid limit midpoint of FVG on retest",
            "long_exit": "Bid", "short_exit": "Ask",
            "intrabar_ambiguity": "SL first", "gap_exit": "opening executable quote",
            "slippage_commission_swap": "not modelled",
        },
        "result": result,
    }
    out = ROOT / "ict_sweep_mss_fvg_march_2026_report.json"
    out.write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(json.dumps({"data_rows": len(data["timestamp"]), **result["summary"]}, indent=2))
    print(f"REPORT={out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
