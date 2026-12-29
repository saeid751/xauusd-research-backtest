#!/usr/bin/env python3
"""Eligibility-only diagnostic for M1/M5/M30 structural stop distances.

Event IDs are stable row offsets in classic_pattern_events.csv. Entry uses the
M1 event's entry_close as a proxy, not the next eligible M1 open. No PnL is
simulated by this script.
"""
from __future__ import annotations
import argparse
import json
import zipfile
from pathlib import Path
import numpy as np
import pandas as pd

COLS = ["pattern", "direction", "timeframe", "split", "pivot_indices",
        "pivot_prices", "confirmation_index", "breakout_index",
        "breakout_time", "entry_close", "atr", "breakout_found"]
TFS = (("M30", "m30_event_id"), ("M5", "m5_event_id"), ("M1", "m1_event_id"))


def numbers(value):
    return np.asarray([float(x) for x in str(value).split(";")], dtype=float)


def last_protective_swing(pivots, direction):
    candidates = []
    for i, value in enumerate(pivots):
        neighbors = []
        if i:
            neighbors.append(pivots[i - 1])
        if i + 1 < len(pivots):
            neighbors.append(pivots[i + 1])
        if direction == "LONG" and all(value < n for n in neighbors):
            candidates.append(i)
        elif direction == "SHORT" and all(value > n for n in neighbors):
            candidates.append(i)
    return float(pivots[candidates[-1]]) if candidates else float("nan")


def read_event_rows(event_zip, wanted):
    found, offset = {}, 0
    with zipfile.ZipFile(event_zip) as zf:
        with zf.open("classic_pattern_events.csv") as stream:
            for chunk in pd.read_csv(stream, usecols=COLS, chunksize=100_000, low_memory=False):
                for row_id in wanted:
                    if offset <= row_id < offset + len(chunk):
                        found[row_id] = chunk.iloc[row_id - offset].to_dict()
                offset += len(chunk)
                if len(found) == len(wanted):
                    break
    if len(found) != len(wanted):
        raise SystemExit(f"EVENT_IDS_NOT_FOUND: {len(wanted) - len(found)}")
    return found


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--event-zip", type=Path, required=True)
    ap.add_argument("--replay-zip", type=Path, required=True)
    ap.add_argument("--out-dir", type=Path, required=True)
    args = ap.parse_args()
    args.out_dir.mkdir(parents=True, exist_ok=True)

    with zipfile.ZipFile(args.replay_zip) as zf:
        chains = pd.read_csv(zf.open("strict_confluence_767.csv"))
    counts = chains.split.value_counts().to_dict()
    if len(chains) != 767 or counts != {"DEV": 596, "VAL": 171}:
        raise SystemExit(f"FROZEN_UNIVERSE_MISMATCH: {len(chains)} {counts}")
    wanted = set(chains.m30_event_id.astype(int)) | set(chains.m5_event_id.astype(int)) | set(chains.m1_event_id.astype(int))
    events = read_event_rows(args.event_zip, wanted)

    output = []
    for chain in chains.itertuples(index=False):
        emap = {}
        for tf, idcol in TFS:
            event_id = int(getattr(chain, idcol))
            event = events[event_id]
            pattern = getattr(chain, f"{tf.lower()}_pattern")
            expected_breakout = pd.Timestamp(getattr(chain, f"{tf.lower()}_breakout_time"))
            if (event["timeframe"] != tf or event["split"] != chain.split
                    or event["direction"] != chain.direction or event["pattern"] != pattern
                    or pd.Timestamp(event["breakout_time"]) != expected_breakout):
                raise SystemExit(f"EVENT_IDENTITY_MISMATCH: {event_id}")
            pivots, indices = numbers(event["pivot_prices"]), numbers(event["pivot_indices"])
            if len(pivots) != len(indices) or not np.isfinite(pivots).all():
                raise SystemExit(f"INVALID_PIVOTS: {event_id}")
            if max(indices) > int(event["confirmation_index"]) or int(event["confirmation_index"]) > int(event["breakout_index"]):
                raise SystemExit(f"PIVOT_CONFIRMATION_BREAKOUT_ORDER_FAIL: {event_id}")
            if not bool(event["breakout_found"]):
                raise SystemExit(f"BREAKOUT_NOT_FOUND: {event_id}")
            emap[tf] = event

        m1 = emap["M1"]
        entry = float(m1["entry_close"])
        if not np.isfinite(entry):
            raise SystemExit(f"INVALID_ENTRY_PROXY: {chain.candidate_id}")
        side = 1 if chain.direction == "LONG" else -1
        row = {"candidate_id": chain.candidate_id, "split": chain.split,
               "direction": chain.direction, "m1_pattern": chain.m1_pattern,
               "m5_pattern": chain.m5_pattern, "m30_pattern": chain.m30_pattern,
               "entry_close_proxy": entry, "m1_atr": float(m1["atr"])}
        for tf in ("M1", "M5", "M30"):
            event = emap[tf]
            pivots, atr = numbers(event["pivot_prices"]), float(event["atr"])
            if not np.isfinite(atr) or atr <= 0:
                raise SystemExit(f"INVALID_ATR: {chain.candidate_id} {tf}")
            anchors = {
                "pattern_extreme": float(pivots.min() if side > 0 else pivots.max()),
                "latest_protective_swing": last_protective_swing(pivots, chain.direction),
            }
            for policy, anchor in anchors.items():
                stop = anchor - side * .25 * atr if np.isfinite(anchor) else float("nan")
                risk = side * (entry - stop) if np.isfinite(stop) else float("nan")
                row[f"{tf}_{policy}_risk_local_atr"] = risk / atr if np.isfinite(risk) else float("nan")
                row[f"{tf}_{policy}_risk_m1_atr"] = risk / float(m1["atr"]) if np.isfinite(risk) else float("nan")
                row[f"{tf}_{policy}_stop"] = stop
        output.append(row)

    d = pd.DataFrame(output)
    d.to_csv(args.out_dir / "stop_timeframe_candidate_diagnostics.csv", index=False)
    summaries = []
    for split, group in d.groupby("split"):
        for tf in ("M1", "M5", "M30"):
            for policy in ("pattern_extreme", "latest_protective_swing"):
                for norm in ("local_atr", "m1_atr"):
                    values = group[f"{tf}_{policy}_risk_{norm}"]
                    valid = values.notna() & (values > 0)
                    eligible = valid & values.between(.5, 2.0, inclusive="both")
                    summaries.append({
                        "split": split, "structure_timeframe": tf, "stop_anchor_policy": policy,
                        "normalization": norm, "signals": len(group),
                        "valid_positive_risk": int(valid.sum()),
                        "eligible_0.5_to_2_ATR": int(eligible.sum()),
                        "below_0.5_ATR": int((valid & (values < .5)).sum()),
                        "above_2_ATR": int((valid & (values > 2)).sum()),
                        "median_risk_ATR": float(values[valid].median()),
                        "p25_risk_ATR": float(values[valid].quantile(.25)),
                        "p75_risk_ATR": float(values[valid].quantile(.75)),
                    })
    pd.DataFrame(summaries).to_csv(args.out_dir / "stop_timeframe_summary.csv", index=False)
    audit = {
        "status": "COMPLETED_ELIGIBILITY_DIAGNOSTIC_ONLY",
        "chains": len(chains), "split_counts": counts, "unique_event_ids_read": len(events),
        "pivot_confirmation_breakout_timing_violations": 0,
        "entry_price_proxy": "M1 event entry_close; not next eligible M1 open",
        "stop_buffer": "0.25 * ATR of structure timeframe",
        "stop_anchor_policies": ["pattern_extreme", "latest_protective_swing"],
        "eligibility_contract": "positive risk distance between 0.5 and 2.0 ATR",
        "pnl_simulated": False, "raw_m1_ohlc_loaded": False,
        "warning": "Eligibility counts are not account-level trades; no exit path was replayed.",
    }
    (args.out_dir / "stop_timeframe_audit.json").write_text(json.dumps(audit, indent=2), encoding="utf-8")
    print(json.dumps(audit, indent=2))


if __name__ == "__main__":
    main()
