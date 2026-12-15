#!/usr/bin/env python3
"""Auditable M15 EMA-cross baseline on a checksum-verified yearly XAUUSD bundle.

Execution: next M1 open; long enters Ask/exits Bid, short enters Bid/exits Ask.
Stops/targets use executable-side M1 extremes; same-bar ambiguity is stop-first.
This is a research baseline, not an ICT strategy or a profitability claim.
"""
from __future__ import annotations
import argparse, hashlib, json, math, tarfile, tempfile
from pathlib import Path
from zoneinfo import ZoneInfo
import numpy as np
import pandas as pd
from market_sessions import last_expected_open_minute_mask

try:
    from .event_blackout import event_blackout_mask
except ImportError:
    from event_blackout import event_blackout_mask


NY=ZoneInfo("America/New_York")
OHLC=["open","high","low","close"]

def sha256(data: bytes)->str: return hashlib.sha256(data).hexdigest()

def load_bundle(path: Path):
    with tarfile.open(path,"r:gz") as tf:
        members={m.name:m for m in tf.getmembers() if m.isfile()}
        if "manifest.json" not in members: raise ValueError("manifest.json missing")
        mf=tf.extractfile(members["manifest.json"])
        manifest=json.load(mf)
        if manifest.get("status")!="QC_PASSED" or not manifest.get("research_eligible",False):
            raise ValueError("yearly bundle is not QC_PASSED/research_eligible")
        frames={}
        for side in ("bid","ask"):
            name=f"parquet/xauusd_{side}_m1.parquet"
            if name not in members: raise ValueError(f"{name} missing")
            raw=tf.extractfile(members[name]).read()
            record=manifest["timeframes"].get(f"xauusd_{side}_m1")
            if not record or sha256(raw)!=record["sha256"] or len(raw)!=record["bytes"]:
                raise ValueError(f"{name} checksum/size mismatch")
            import io
            df=pd.read_parquet(io.BytesIO(raw))
            if "timestamp" in df.columns: df["timestamp"]=pd.to_datetime(df["timestamp"],utc=True); df=df.set_index("timestamp")
            else: df.index=pd.to_datetime(df.index,utc=True)
            df=df.sort_index()
            if df.index.has_duplicates or not df.index.is_monotonic_increasing: raise ValueError(f"{side}: invalid M1 index")
            if "is_complete" in df and not df["is_complete"].fillna(False).all(): raise ValueError(f"{side}: incomplete M1 bars")
            frames[side]=df
    if not frames["bid"].index.equals(frames["ask"].index): raise ValueError("Bid/Ask M1 timestamps are not aligned")
    return manifest,frames["bid"],frames["ask"]

def make_signals(bid: pd.DataFrame, ask: pd.DataFrame):
    """Build completed M15 signals without deriving candle ranges from M1 closes.

    EMA uses the midpoint of Bid/Ask closes. ATR uses true Bid M1 high/low
    extremes aggregated into M15 bars. A signal is timestamped at the M15
    close and can only execute on an M1 row with that exact timestamp.
    """
    if not bid.index.equals(ask.index):
        raise ValueError("Bid/Ask M1 timestamps are not aligned")
    if bid.index.tz is None or ask.index.tz is None or str(bid.index.tz) != "UTC" or str(ask.index.tz) != "UTC":
        raise ValueError("Bid/Ask M1 indexes must be timezone-aware UTC")
    if not bid.index.is_monotonic_increasing or bid.index.has_duplicates:
        raise ValueError("M1 index must be strictly increasing and unique")
    if (bid.index != bid.index.floor("min")).any():
        raise ValueError("M1 timestamps must be minute-aligned")
    required = {"open", "high", "low", "close"}
    if not required.issubset(bid.columns) or not required.issubset(ask.columns):
        raise ValueError("Bid/Ask M1 OHLC columns are required")

    mid_close = (bid["close"].astype(float) + ask["close"].astype(float)) / 2.0
    grouped_bid = bid[["open", "high", "low", "close"]].astype(float).resample(
        "15min", label="left", closed="left"
    )
    source_counts = mid_close.resample("15min", label="left", closed="left").count()
    m15 = pd.DataFrame({
        "open": grouped_bid["open"].first(),
        "high": grouped_bid["high"].max(),
        "low": grouped_bid["low"].min(),
        "close": mid_close.resample("15min", label="left", closed="left").last(),
    })
    # Exactly 15 unique minute slots in a 15-minute bucket means no missing M1.
    m15 = m15.loc[source_counts.eq(15)].dropna()
    if m15.empty:
        return pd.DataFrame({"signal": pd.Series(dtype="int8"),
                             "atr": pd.Series(dtype="float64")})

    fast = m15["close"].ewm(span=20, adjust=False, min_periods=20).mean()
    slow = m15["close"].ewm(span=50, adjust=False, min_periods=50).mean()
    previous = fast.shift(1) - slow.shift(1)
    current = fast - slow
    true_range = pd.concat([
        m15["high"] - m15["low"],
        (m15["high"] - m15["close"].shift()).abs(),
        (m15["low"] - m15["close"].shift()).abs(),
    ], axis=1).max(axis=1)
    atr = true_range.rolling(14, min_periods=14).mean()
    signals = pd.DataFrame({"signal": 0, "atr": atr}, index=m15.index)
    signals.loc[(previous <= 0) & (current > 0), "signal"] = 1
    signals.loc[(previous >= 0) & (current < 0), "signal"] = -1
    # M15 label is its opening time; actionable time is its completed close.
    signals.index = signals.index + pd.Timedelta(minutes=15)
    return signals


def in_killzone(ts):
    local = ts.tz_convert(NY)
    minutes = local.hour * 60 + local.minute
    return 120 <= minutes < 300 or 420 <= minutes < 600


def resolve_risk_distance(entry, side, atr, stop_price=None, fallback_stop_atr=1.5,
                         min_stop_atr=0.5, max_stop_atr=2.0):
    """Resolve a signal-specific structural stop, bounded to 0.5-2.0 ATR.

    Returns (risk_per_unit, source, reference_stop_price). Invalid/missing
    structural stops fall back to the configured ATR stop; no future data is used.
    """
    if side not in (-1, 1):
        raise ValueError("side must be +1 or -1")
    if not math.isfinite(float(atr)) or float(atr) <= 0:
        raise ValueError("atr must be finite and positive")
    if not (0 < min_stop_atr <= max_stop_atr):
        raise ValueError("invalid ATR stop bounds")
    atr = float(atr)
    fallback = min(max(float(fallback_stop_atr), min_stop_atr), max_stop_atr) * atr
    if stop_price is None:
        return fallback, "atr_fallback_missing", None
    try:
        reference = float(stop_price)
    except (TypeError, ValueError):
        return fallback, "atr_fallback_invalid", None
    if not math.isfinite(reference):
        return fallback, "atr_fallback_invalid", None
    raw = float(entry) - reference if side == 1 else reference - float(entry)
    if not math.isfinite(raw) or raw <= 0:
        return fallback, "atr_fallback_wrong_side", reference
    bounded = min(max(raw, min_stop_atr * atr), max_stop_atr * atr)
    source = "signal_stop" if math.isclose(bounded, raw, rel_tol=1e-12, abs_tol=1e-12) else "signal_stop_clamped"
    return bounded, source, reference


def simulate(bid, ask, signals, risk_fraction=0.005, stop_atr=1.5, target_r=2.0,
             max_trades_per_day=2, slippage=0.0, flat_time_et=None,
             daily_loss_limit_r=None, events=None, event_blackout_minutes=15,
             include_inferred_events=True, session_close_mask=None, zero_spread=False,
             stop_atr_min=0.5, stop_atr_max=2.0,
             missing_expected_open_minutes=None):
    """Conservative Bid/Ask execution; R-normalized, not account-position sizing.

    risk_fraction is retained for call compatibility only. R results do not
    imply a 0.5% account return because contract size, equity and quantity are
    not supplied. zero_spread=True executes both sides at the BID/ASK midpoint
    (the user's stated LiteFinance spread assumption); the default preserves
    source BID/ASK spread. Optional flat_time_et and daily_loss_limit_r implement
    the project's 16:00 ET and -2R daily controls when explicitly enabled.
    """
    if not bid.index.equals(ask.index):
        raise ValueError("Bid/Ask M1 timestamps are not aligned")
    if bid.index.tz is None or ask.index.tz is None or str(bid.index.tz) != "UTC" or str(ask.index.tz) != "UTC":
        raise ValueError("Bid/Ask M1 indexes must be timezone-aware UTC")
    if signals.index.tz is None or str(signals.index.tz) != "UTC":
        raise ValueError("Signal index must be timezone-aware UTC")
    if not bid.index.is_monotonic_increasing or bid.index.has_duplicates:
        raise ValueError("M1 index must be strictly increasing and unique")
    if not signals.index.is_monotonic_increasing or signals.index.has_duplicates:
        raise ValueError("Signal index must be strictly increasing and unique")
    if stop_atr <= 0 or target_r <= 0 or slippage < 0:
        raise ValueError("stop_atr/target_r must be positive and slippage non-negative")
    if flat_time_et is not None:
        hh, mm = map(int, flat_time_et.split(":"))
        if not (0 <= hh <= 23 and 0 <= mm <= 59):
            raise ValueError("flat_time_et must be HH:MM")
        flat_minutes = hh * 60 + mm
    else:
        flat_minutes = None

    idx = bid.index
    if missing_expected_open_minutes is None:
        missing_index = pd.DatetimeIndex([])
    else:
        missing_index = pd.DatetimeIndex(missing_expected_open_minutes)
        if len(missing_index) and missing_index.tz is None:
            raise ValueError("missing expected-open minutes must be timezone-aware UTC")
        if len(missing_index):
            missing_index = missing_index.tz_convert("UTC").sort_values().unique()
    missing_ns = missing_index.asi8 if len(missing_index) else np.array([], dtype="int64")
    index_ns = idx.asi8
    if events is not None:
        event_mask = event_blackout_mask(
            idx, events, window_minutes=event_blackout_minutes,
            include_inferred=include_inferred_events,
        ).to_numpy(dtype=bool)
    else:
        event_mask = np.zeros(len(idx), dtype=bool)
    if session_close_mask is None:
        session_close_mask = np.zeros(len(idx), dtype=bool)
    elif isinstance(session_close_mask, pd.Series):
        if not session_close_mask.index.equals(idx):
            raise ValueError("session_close_mask index must match Bid/Ask M1 index")
        session_close_mask = session_close_mask.to_numpy(dtype=bool)
    else:
        session_close_mask = np.asarray(session_close_mask, dtype=bool)
        if len(session_close_mask) != len(idx):
            raise ValueError("session_close_mask length must match Bid/Ask M1 index")
    trades = []
    day_counts = {}
    daily_r = {}
    position = None
    signal_map = signals.to_dict("index")

    b_low = bid["low"].to_numpy(dtype=float)
    b_high = bid["high"].to_numpy(dtype=float)
    b_open = bid["open"].to_numpy(dtype=float)
    b_close = bid["close"].to_numpy(dtype=float)
    a_low = ask["low"].to_numpy(dtype=float)
    a_high = ask["high"].to_numpy(dtype=float)
    a_open = ask["open"].to_numpy(dtype=float)
    a_close = ask["close"].to_numpy(dtype=float)

    if not isinstance(zero_spread, (bool, np.bool_)):
        raise ValueError("zero_spread must be boolean")
    if zero_spread:
        mid_open = (b_open + a_open) / 2.0
        mid_high = (b_high + a_high) / 2.0
        mid_low = (b_low + a_low) / 2.0
        mid_close = (b_close + a_close) / 2.0
        b_open = a_open = mid_open
        b_high = a_high = mid_high
        b_low = a_low = mid_low
        b_close = a_close = mid_close

    def finish(pos, ts, raw_exit, reason, slip):
        side = pos["side"]
        exit_px = raw_exit - slip if side == 1 else raw_exit + slip
        pnl = (exit_px - pos["entry_price"]) * side
        r_mult = pnl / pos["risk_per_unit"]
        trade = {**pos, "exit_time": ts.isoformat(), "exit_price": exit_px,
                 "exit_reason": reason, "pnl_price": pnl, "r_multiple": r_mult,
                 "spread_mode": "zero_spread_midpoint" if zero_spread else "source_bid_ask"}
        trades.append(trade)
        day = ts.tz_convert(NY).date().isoformat()
        daily_r[day] = daily_r.get(day, 0.0) + r_mult

    for i, ts in enumerate(idx):
        local = ts.tz_convert(NY)
        day = local.date().isoformat()
        minute_of_day = local.hour * 60 + local.minute
        closed_this_bar = False

        data_gap_before = False
        if i > 0 and len(missing_ns):
            left = np.searchsorted(
                missing_ns, index_ns[i - 1] + 60 * 1_000_000_000, side="left"
            )
            right = np.searchsorted(missing_ns, index_ns[i], side="left")
            data_gap_before = right > left

        if data_gap_before:
            # Unknown expected-open prices invalidate normal stop/target path
            # assumptions. Exit at the first available executable quote; if
            # that quote has crossed a stop, use the worse opening fill.
            if position is not None:
                side = position["side"]
                daily_stop = position.get("daily_stop")
                daily_stop_active = daily_stop is not None and (
                    (side == 1 and daily_stop > position["stop"]) or
                    (side == -1 and daily_stop < position["stop"])
                )
                effective_stop = (
                    max(position["stop"], daily_stop) if side == 1 and daily_stop is not None
                    else min(position["stop"], daily_stop) if side == -1 and daily_stop is not None
                    else position["stop"]
                )
                opening = b_open[i] if side == 1 else a_open[i]
                if side == 1 and opening <= effective_stop:
                    reason = "daily_loss_gap" if daily_stop_active else "stop_gap"
                    raw_exit = opening
                elif side == -1 and opening >= effective_stop:
                    reason = "daily_loss_gap" if daily_stop_active else "stop_gap"
                    raw_exit = opening
                elif side == 1 and opening >= position["target"]:
                    reason, raw_exit = "target", position["target"]
                elif side == -1 and opening <= position["target"]:
                    reason, raw_exit = "target", position["target"]
                else:
                    reason, raw_exit = "data_gap_exit", opening
                finish(position, ts, float(raw_exit), reason, slippage)
                position = None
            closed_this_bar = True
        elif position is not None:
            side = position["side"]
            # Flatten at the first M1 open at/after the configured ET cutoff.
            if flat_minutes is not None and minute_of_day >= flat_minutes:
                raw_exit = b_open[i] if side == 1 else a_open[i]
                finish(position, ts, float(raw_exit), "end_of_day", slippage)
                position = None
                closed_this_bar = True
            else:
                # Exit is executed on the opposite quote side. A stop gap fills
                # at the worse opening quote; a target limit is conservatively
                # filled at its limit, not at a more favorable gap-open.
                if daily_loss_limit_r is not None:
                    remaining_r = max(0.0, abs(daily_loss_limit_r) + daily_r.get(day, 0.0))
                    position["daily_stop"] = position["entry_price"] - side * remaining_r * position["risk_per_unit"]
                daily_stop = position.get("daily_stop")
                daily_stop_active = daily_stop is not None and (
                    (side == 1 and daily_stop > position["stop"]) or
                    (side == -1 and daily_stop < position["stop"])
                )
                effective_stop = (
                    max(position["stop"], daily_stop) if side == 1 and daily_stop is not None
                    else min(position["stop"], daily_stop) if side == -1 and daily_stop is not None
                    else position["stop"]
                )
                if side == 1:
                    opening = b_open[i]
                    if opening <= effective_stop:
                        reason, raw_exit = ("daily_loss_gap" if daily_stop_active else "stop_gap"), opening
                    elif opening >= position["target"]:
                        reason, raw_exit = "target", position["target"]
                    else:
                        stop_hit = b_low[i] <= effective_stop
                        target_hit = b_high[i] >= position["target"]
                        if stop_hit or target_hit:
                            reason = ("daily_loss_stop" if daily_stop_active else "stop") if stop_hit else "target"
                            raw_exit = effective_stop if stop_hit else position["target"]
                        else:
                            reason = None
                else:
                    opening = a_open[i]
                    if opening >= effective_stop:
                        reason, raw_exit = ("daily_loss_gap" if daily_stop_active else "stop_gap"), opening
                    elif opening <= position["target"]:
                        reason, raw_exit = "target", position["target"]
                    else:
                        stop_hit = a_high[i] >= effective_stop
                        target_hit = a_low[i] <= position["target"]
                        if stop_hit or target_hit:
                            reason = ("daily_loss_stop" if daily_stop_active else "stop") if stop_hit else "target"
                            raw_exit = effective_stop if stop_hit else position["target"]
                        else:
                            reason = None
                if reason is not None:
                    finish(position, ts, float(raw_exit), reason, slippage)
                    position = None
                    closed_this_bar = True

        # If this is the final expected open minute before a scheduled closure,
        # process its intrabar stop/target first, then flatten at its close.
        if position is not None and session_close_mask[i]:
            side = position["side"]
            raw_exit = b_close[i] if side == 1 else a_close[i]
            finish(position, ts, float(raw_exit), "session_close", slippage)
            position = None
            closed_this_bar = True

        # Do not close and reopen on the same M1 bar. Never open on the final
        # expected minute before a scheduled market closure.
        if closed_this_bar or position is not None or session_close_mask[i]:
            continue
        if flat_minutes is not None and minute_of_day >= flat_minutes:
            continue
        if daily_loss_limit_r is not None and daily_r.get(day, 0.0) <= -abs(daily_loss_limit_r):
            continue

        signal = signal_map.get(ts)
        if event_mask[i]:
            continue
        if not signal or int(signal["signal"]) == 0:
            continue
        atr = float(signal["atr"])
        if not math.isfinite(atr) or atr <= 0 or not in_killzone(ts):
            continue
        if day_counts.get(day, 0) >= max_trades_per_day:
            continue

        side = int(signal["signal"])
        entry = float(a_open[i] if side == 1 else b_open[i])
        entry += slippage if side == 1 else -slippage
        risk, stop_distance_source, stop_reference_price = resolve_risk_distance(
            entry, side, atr, signal.get("stop_price"), stop_atr,
            stop_atr_min, stop_atr_max
        )
        stop = entry - risk * side
        target = entry + risk * target_r * side
        daily_stop = None
        if daily_loss_limit_r is not None:
            remaining_r = max(0.0, abs(daily_loss_limit_r) + daily_r.get(day, 0.0))
            daily_stop = entry - side * remaining_r * risk
        position = {
            "side": side, "entry_time": ts.isoformat(), "entry_price": entry,
            "stop": stop, "target": target, "risk_per_unit": risk,
            "stop_distance_source": stop_distance_source,
            "stop_reference_price": stop_reference_price,
            "daily_stop": daily_stop,
            "signal_bar": (ts - pd.Timedelta(minutes=15)).isoformat(), "atr": atr,
        }
        day_counts[day] = day_counts.get(day, 0) + 1

        # Evaluate the entry M1 candle after its open; daily stop and trade
        # stop are combined, and stop-first applies if both stop and target hit.
        daily_stop_active = daily_stop is not None and (
            (side == 1 and daily_stop > stop) or (side == -1 and daily_stop < stop)
        )
        effective_stop = max(stop, daily_stop) if side == 1 and daily_stop is not None else (
            min(stop, daily_stop) if side == -1 and daily_stop is not None else stop
        )
        if side == 1:
            stop_hit, target_hit = b_low[i] <= effective_stop, b_high[i] >= target
        else:
            stop_hit, target_hit = a_high[i] >= effective_stop, a_low[i] <= target
        if stop_hit or target_hit:
            reason = ("daily_loss_stop" if daily_stop_active else "stop") if stop_hit else "target"
            raw_exit = effective_stop if stop_hit else target
            finish(position, ts, float(raw_exit), reason, slippage)
            position = None

    if position is not None and len(idx):
        side = position["side"]
        raw_exit = b_close[-1] if side == 1 else a_close[-1]
        finish(position, idx[-1], float(raw_exit), "end_of_data", slippage)
    return pd.DataFrame(trades)

def metrics(trades):
    if trades.empty: return {"trades":0,"win_rate":0.0,"expectancy_r":0.0,"profit_factor":0.0,"max_drawdown_r":0.0}
    r=trades["r_multiple"].astype(float)
    wins=float(r[r>0].sum()); losses=float(-r[r<0].sum())
    equity=r.cumsum(); peak=equity.cummax().clip(lower=0.0); dd=equity-peak
    return {"trades":int(len(r)),"win_rate":float((r>0).mean()),
            "expectancy_r":float(r.mean()),"profit_factor":float(wins/losses) if losses else (None if wins else 0.0),
            "max_drawdown_r":float(dd.min()),"net_r":float(r.sum()),
            "median_r":float(r.median()),"average_hold_minutes":float(
                (pd.to_datetime(trades["exit_time"])-pd.to_datetime(trades["entry_time"])).dt.total_seconds().mean()/60)}

def run_backtest(bundle:Path, output:Path, event_calendar:Path|None=None):
    output.parent.mkdir(parents=True,exist_ok=True)
    manifest,bid,ask=load_bundle(bundle)
    signals=make_signals(bid,ask)
    events=pd.read_csv(event_calendar) if event_calendar else None
    session_close_mask=last_expected_open_minute_mask(bid.index).to_numpy(dtype=bool)
    scenarios={}
    for name,slip in (("base",0.0),("slippage_0_05",0.05),("slippage_0_10",0.10)):
        trades=simulate(bid,ask,signals,slippage=slip,flat_time_et="16:00",daily_loss_limit_r=2.0,
                        events=events,event_blackout_minutes=15,include_inferred_events=True,
                        session_close_mask=session_close_mask)
        scenarios[name]=metrics(trades)
        if name=="base": trades.to_csv(output.with_suffix(".trades.csv"),index=False)
    report={"status":"COMPLETED","strategy":"M15 EMA20/EMA50 crossover, ATR14 stop 1.5x, target 2R",
            "execution":"next M1 open; long Ask/Bid, short Bid/Ask; SL-first; no synthetic bars",
            "filters":"New York London/NY killzones; max 2 entries per NY day; one open position; flatten at 16:00 ET; enforce -2R daily realized+open loss limit; event blackout +/-15m when calendar supplied",
            "risk_model":"R-normalized results; 0.5% is a nominal research assumption only and is not used for position sizing; no account-return or compounding claim",
            "dataset":{"start":manifest.get("start"),"end_exclusive":manifest.get("end_exclusive"),
                       "bundle_status":manifest.get("status"),"bid_rows":len(bid),"ask_rows":len(ask)},
            "event_calendar":{"path":str(event_calendar) if event_calendar else None,
                              "event_count":len(events) if events is not None else 0,
                              "blackout_minutes":15 if events is not None else None,
                              "includes_inferred_fomc_times":True if events is not None else None},
            "scenarios":scenarios,
            "limitations":["One-year sample only; not sufficient to establish robust edge.",
                           "No economic-news blackout is applied when --event-calendar is omitted; inferred FOMC timestamps require sensitivity testing.",
                           "No commissions or broker-specific slippage calibration.",
                           "EMA crossover is a baseline comparator, not an ICT setup.",
                           "risk_fraction is not used to calculate contract quantity or account returns."]}
    output.parent.mkdir(parents=True,exist_ok=True)
    output.write_text(json.dumps(report,indent=2,allow_nan=False)+"\n",encoding="utf-8")
    return report

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--bundle",type=Path,required=True); p.add_argument("--output",type=Path,required=True)
    p.add_argument("--event-calendar",type=Path,default=None)
    a=p.parse_args(); result=run_backtest(a.bundle,a.output,a.event_calendar); print(json.dumps(result,indent=2,allow_nan=False))
if __name__=="__main__": main()
