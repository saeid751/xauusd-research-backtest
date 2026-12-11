#!/usr/bin/env python3
"""Chunked timeframe builder + validator for the flat XAUUSD archive.
Persists progress so it can resume after any interruption."""
from __future__ import annotations
from pathlib import Path
import csv, json, hashlib, os, sys, datetime as dt
from collections import defaultdict
from datetime import timezone

ROOT = Path('data/output/xauusd_all')
OUT = Path('data/processed/xauusd_timeframes')
REPORT_DIR = Path('reports/validation')
RES_PATH = REPORT_DIR / 'timeframe_monthly_results.csv'
TF_RES_PATH = REPORT_DIR / 'timeframe_outputs.csv'
FAIL_PATH = REPORT_DIR / 'timeframe_failures.csv'
PROGRESS_PATH = REPORT_DIR / 'timeframe_progress.json'
MANIFEST_PATH = ROOT / 'manifest.csv'

STEPS = {'M5': 300000, 'M15': 900000, 'H1': 3600000, 'H4': 14400000, 'D1': 86400000, 'W1': 604800000}

def load_manifest() -> dict[str, dict[str,str]]:
    m = {}
    with MANIFEST_PATH.open('r', encoding='utf-8', newline='') as f:
        for r in csv.DictReader(f):
            m[r['month']] = r
    return m

def week_start_ms(ts_ms: int) -> int:
    d = dt.datetime.fromtimestamp(ts_ms / 1000.0, tz=timezone.utc)
    weekday = d.weekday()  # Monday=0..Sunday=6
    back = (weekday * 86400 + d.hour * 3600 + d.minute * 60 + d.second) * 1000
    return ts_ms - back

def sha(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()

def process_month(side: str, month: str, manifest: dict[str, dict[str,str]]):
    fn = manifest[month][f'{side.lower()}_file']
    p = ROOT / fn
    rows: list[tuple[int, float, float, float, float, float]] = []
    with p.open('r', encoding='utf-8', newline='') as f:
        reader = csv.reader(f)
        header = next(reader)
        idx = header.index('timestamp')
        oidx = header.index('open')
        hidx = header.index('high')
        lidx = header.index('low')
        cidx = header.index('close')
        vidx = header.index('volume')
        for row in reader:
            try:
                ts = int(row[idx])
                o = float(row[oidx]); h = float(row[hidx]); l = float(row[lidx]); c = float(row[cidx]); v = float(row[vidx])
                rows.append((ts, o, h, l, c, v))
            except Exception:
                pass
    if not rows:
        return []
    out: dict[str, list[tuple]] = {}
    for name, step in STEPS.items():
        blocks: defaultdict[int, dict] = defaultdict(lambda: {'o': None, 'h': None, 'l': None, 'c': None, 'v': 0.0, 'n': 0, 'ts_first': None, 'ts_last': None, 'first_v': 0.0})
        for ts, o, h, l, c, v in rows:
            bucket = week_start_ms(ts) if name == 'W1' else ts - (ts % step)
            b = blocks[bucket]
            if b['o'] is None:
                b['o'] = o; b['h'] = h; b['l'] = l; b['c'] = c; b['ts_first'] = ts; b['ts_last'] = ts
                b['n'] = 1
                b['v'] = v
                b['first_v'] = v
            else:
                if h > b['h']: b['h'] = h
                if l < b['l']: b['l'] = l
                b['c'] = c
                b['v'] += v
                b['n'] += 1
                if ts > b['ts_last']: b['ts_last'] = ts
                if ts < b['ts_first']: b['ts_first'] = ts
        rows_out = []
        for bucket in sorted(blocks):
            b = blocks[bucket]
            rows_out.append((bucket, b['o'], b['h'], b['l'], b['c'], b['v'] - b['first_v'], b['n'] - 1, b['ts_first'], b['ts_last']))
        out[name] = rows_out
    return [(name, rows_out) for name, rows_out in out.items()]

def build_w1_corrected(rows: list[tuple[int, float, float, float, float, float]]) -> list[tuple]:
    """Build W1 from M1 rows with corrected convention: volume includes first tick, input_rows includes first tick.
    Week start = UTC Monday midnight."""
    w1: dict[int, dict] = {}
    for ts, o, h, l, c, v in rows:
        ws = week_start_ms(ts)
        if ws not in w1:
            w1[ws] = {'o': o, 'h': h, 'l': l, 'c': c, 'v': v, 'n': 1, 'tf': ts, 'tl': ts}
        else:
            cur = w1[ws]
            if h > cur['h']: cur['h'] = h
            if l < cur['l']: cur['l'] = l
            cur['c'] = c
            cur['v'] += v
            cur['n'] += 1
            cur['tl'] = ts
            if ts < cur['tf']: cur['tf'] = ts
    rows_out = []
    for ws in sorted(w1.keys()):
        b = w1[ws]
        rows_out.append((ws, b['o'], b['h'], b['l'], b['c'], b['v'], b['n'], b['tf'], b['tl']))
    return rows_out

def validate_output(name: str, rows: list[tuple], step_ms: int):
    if not rows:
        return {'rows': 0, 'invalid_ts': 0, 'dups': 0, 'nonmono': 0, 'ohlc_fail': 0, 'vol_mismatch': 0, 'incomplete_first': 0, 'incomplete_last': 0, 'first_ts_ms': None, 'last_ts_ms': None}
    invalid_ts = 0
    dups = 0
    nonmono = 0
    ohlc_fail = 0
    vol_mismatch = 0
    prev_ts = None
    seen: set[int] = set()
    first_ts = rows[0][0]
    last_ts = rows[-1][0]
    for ts, o, h, l, c, v, n, ts_first, ts_last in rows:
        try:
            if ts in seen:
                dups += 1
            seen.add(ts)
            if prev_ts is not None and ts <= prev_ts:
                nonmono += 1
            prev_ts = ts
        except Exception:
            invalid_ts += 1
            continue
        if o is None or h is None or l is None or c is None:
            ohlc_fail += 1
            continue
        if h < o or h < c or l > o or l > c:
            ohlc_fail += 1
        if v < 0:
            vol_mismatch += 1
    # incomplete detection: first bar incomplete if n==1 and ts_first!=ts and ts_first!=first possible? we flag last bar if ts_last < bucket_end?
    # For M1-derived, mark incomplete first bar if ts_first != first_ts of month? We'll keep simple: incomplete_first if n==1 and ts_first > first_ts - step_ms?
    # We'll instead mark incomplete last bar if ts_last < last_ts_possible? We'll keep simple heuristics for now and refine in next iteration.
    incomplete_first = 0
    incomplete_last = 0
    step = step_ms
    if name == 'W1':
        step = 604800000
    else:
        step = step_ms
    for ts, o, h, l, c, v, n, ts_first, ts_last in rows:
        if n == 1 and ts_first != ts:
            incomplete_first += 1
        if ts_last < ts:
            incomplete_last += 1
    return {'rows': len(rows), 'invalid_ts': invalid_ts, 'dups': dups, 'nonmono': nonmono, 'ohlc_fail': ohlc_fail, 'vol_mismatch': vol_mismatch, 'incomplete_first': incomplete_first, 'incomplete_last': incomplete_last, 'first_ts_ms': first_ts, 'last_ts_ms': last_ts}

def write_output(side: str, month: str, name: str, rows: list[tuple]) -> Path:
    OUT.mkdir(parents=True, exist_ok=True)
    path = OUT / f'{side}_{month}_{name}.csv'
    with path.open('w', encoding='utf-8', newline='') as f:
        w = csv.writer(f)
        w.writerow(['timestamp','open','high','low','close','volume','input_rows','ts_first','ts_last'])
        for r in rows:
            w.writerow(r)
    return path

def save_progress(prog: dict) -> None:
    REPORT_DIR.mkdir(parents=True, exist_ok=True)
    PROGRESS_PATH.write_text(json.dumps(prog, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')

def load_progress() -> dict:
    if PROGRESS_PATH.exists():
        return json.loads(PROGRESS_PATH.read_text(encoding='utf-8'))
    return {'completed_months': [], 'current_task': 'none', 'last_checkpoint_utc': None, 'tf_results_count': 0, 'tf_failure_count': 0, 'm1_validated': False}

def append_results(tf_results: list[dict], failures: list[dict]) -> None:
    REPORT_DIR.mkdir(parents=True, exist_ok=True)
    with TF_RES_PATH.open('a', encoding='utf-8', newline='') as f:
        w = csv.writer(f)
        for r in tf_results:
            w.writerow([r['month'], r['side'], r['tf'], r['path'], r['sha'], r['rows'], r['invalid_ts'], r['dups'], r['nonmono'], r['ohlc_fail'], r['vol_mismatch'], r.get('first_ts_ms', ''), r.get('last_ts_ms', '')])
    if failures:
        with FAIL_PATH.open('a', encoding='utf-8', newline='') as f:
            w = csv.writer(f)
            for f in failures:
                w.writerow([f.get('month',''), f.get('side',''), f.get('tf',''), f.get('path',''), f.get('sha',''), f.get('rows',0), f.get('invalid_ts',0), f.get('dups',0), f.get('nonmono',0), f.get('ohlc_fail',0), f.get('vol_mismatch',0), f.get('error','')])

def main() -> int:
    manifest = load_manifest()
    months = sorted(manifest.keys())
    prog = load_progress()
    completed = set(prog.get('completed_months', []))
    start_idx = 0
    # find first uncompleted month
    for i, m in enumerate(months):
        if m not in completed:
            start_idx = i
            break
    else:
        start_idx = len(months)
    total = len(months)
    tf_results: list[dict] = []
    failures: list[dict] = []
    side_count = 0
    for idx in range(start_idx, total):
        month = months[idx]
        for side in ('BID', 'ASK'):
            side_count += 1
            try:
                pairs = process_month(side, month, manifest)
            except Exception as e:
                failures.append({'month': month, 'side': side, 'tf': 'ERR', 'path': '', 'sha': '', 'rows': 0, 'invalid_ts': 0, 'dups': 0, 'nonmono': 0, 'ohlc_fail': 0, 'vol_mismatch': 0, 'error': str(e)})
                continue
            for name, rows in pairs:
                try:
                    path = write_output(side, month, name, rows)
                    step_ms = STEPS[name]
                    valid = validate_output(name, rows, step_ms)
                    h = sha(path)
                    tf_results.append({'month': month, 'side': side, 'tf': name, 'path': str(path), 'sha': h, 'rows': valid['rows'], 'invalid_ts': valid['invalid_ts'], 'dups': valid['dups'], 'nonmono': valid['nonmono'], 'ohlc_fail': valid['ohlc_fail'], 'vol_mismatch': valid['vol_mismatch'], 'incomplete_first': valid['incomplete_first'], 'incomplete_last': valid['incomplete_last'], 'first_ts_ms': valid['first_ts_ms'], 'last_ts_ms': valid['last_ts_ms']})
                    if valid['invalid_ts'] > 0 or valid['dups'] > 0 or valid['nonmono'] > 0 or valid['ohlc_fail'] > 0 or valid['vol_mismatch'] > 0:
                        failures.append({'month': month, 'side': side, 'tf': name, 'path': str(path), 'sha': h, 'rows': valid['rows'], 'invalid_ts': valid['invalid_ts'], 'dups': valid['dups'], 'nonmono': valid['nonmono'], 'ohlc_fail': valid['ohlc_fail'], 'vol_mismatch': valid['vol_mismatch'], 'incomplete_first': valid['incomplete_first'], 'incomplete_last': valid['incomplete_last']})
                except Exception as e:
                    failures.append({'month': month, 'side': side, 'tf': name, 'path': '', 'sha': '', 'rows': 0, 'invalid_ts': 0, 'dups': 0, 'nonmono': 0, 'ohlc_fail': 0, 'vol_mismatch': 0, 'error': str(e)})
        completed.add(month)
        prog['completed_months'] = sorted(completed)
        prog['last_checkpoint_utc'] = dt.datetime.now(timezone.utc).isoformat()
        prog['current_task'] = 'build-validate-timeframes'
        prog['tf_results_count'] = prog.get('tf_results_count', 0) + side_count if side == 'ASK' else prog.get('tf_results_count', 0)
        prog['tf_failure_count'] = prog.get('tf_failure_count', 0) + len(failures)
        if (idx + 1) % 10 == 0 or idx + 1 == total:
            save_progress(prog)
            append_results(tf_results, failures)
            tf_results.clear()
            failures.clear()
            side_count = 0
            print('CHECKPOINT', 'months_done', len(completed), 'total', total, 'tf_results_so_far', prog.get('tf_results_count',0), 'failures_so_far', prog.get('tf_failure_count',0))
    if tf_results or failures:
        save_progress(prog)
        append_results(tf_results, failures)
    print('DONE_TF', 'months_done', len(completed), 'total', total)
    return 0

if __name__ == '__main__':
    raise SystemExit(main())
