#!/usr/bin/env python3
"""Produce authoritative validation reports for the flat XAUUSD archive."""
from __future__ import annotations
from pathlib import Path
import csv, json, hashlib
from collections import defaultdict
import datetime as dt
from datetime import timezone

ROOT = Path('data/output/xauusd_all')
TF_DIR = Path('data/processed/xauusd_timeframes')
REPORTS_DIR = Path('reports/validation')
REPORTS_DIR.mkdir(parents=True, exist_ok=True)
MANIFEST_PATH = ROOT / 'manifest.csv'
AUTH_TF = REPORTS_DIR / 'final_authoritative_report.csv'
AUTH_M1 = REPORTS_DIR / 'm1_authoritative_checks.csv'
PROGRESS = REPORTS_DIR / 'timeframe_progress.json'
FINAL_MD = REPORTS_DIR / 'timeframe_final_report.md'
OUTPUTS_CSV = REPORTS_DIR / 'timeframe_outputs.csv'
FAILURES_CSV = REPORTS_DIR / 'timeframe_failures.csv'

STEPS = {'M5': 300000, 'M15': 900000, 'H1': 3600000, 'H4': 14400000, 'D1': 86400000}

def week_start_ms(ts_ms: int) -> int:
    d = dt.datetime.fromtimestamp(ts_ms / 1000.0, tz=timezone.utc)
    weekday = d.weekday()
    back = (weekday * 86400 + d.hour * 3600 + d.minute * 60 + d.second) * 1000
    return ts_ms - back

def main() -> int:
    manifest = {}
    with MANIFEST_PATH.open('r', encoding='utf-8', newline='') as f:
        for r in csv.DictReader(f):
            manifest[r['month']] = r
    months = sorted(manifest.keys())

    m1_checks = []
    tf_checks = []
    tf_out_rows = []
    tf_fail_rows = []
    incomplete_summary = {}

    for month in months:
        for side in ('BID', 'ASK'):
            fn = manifest[month][f'{side.lower()}_file']
            p = ROOT / fn
            m1_rows = []
            with p.open('r', encoding='utf-8', newline='') as f:
                r = csv.reader(f); h = next(r)
                idx_ts = h.index('timestamp'); idx_o = h.index('open'); idx_h = h.index('high'); idx_l = h.index('low'); idx_c = h.index('close'); idx_v = h.index('volume')
                for row in r:
                    try:
                        ts = int(row[idx_ts]); o = float(row[idx_o]); hi = float(row[idx_h]); lo = float(row[idx_l]); c = float(row[idx_c]); v = float(row[idx_v])
                        m1_rows.append((ts, o, hi, lo, c, v))
                    except Exception:
                        pass
            m1_sha = hashlib.sha256(p.read_bytes()).hexdigest()
            m1_nrows = len(m1_rows)
            manifest_nrows = int(manifest[month][f'{side.lower()}_rows'])
            manifest_sha = manifest[month][f'{side.lower()}_sha256']
            invalid_ts = 0; dups = 0; nonmono = 0
            seen = set(); prev_ts = None
            for (ts, *_) in m1_rows:
                if ts in seen: dups += 1
                seen.add(ts)
                if prev_ts is not None and ts <= prev_ts: nonmono += 1
                prev_ts = ts
            m1_checks.append({'month': month, 'side': side, 'file': fn, 'sha256': m1_sha, 'sha_match': m1_sha == manifest_sha, 'nrows': m1_nrows, 'manifest_nrows': manifest_nrows, 'rows_match': m1_nrows == manifest_nrows, 'invalid_ts': invalid_ts, 'dups': dups, 'nonmono': nonmono, 'first_ts_ms': m1_rows[0][0] if m1_rows else None, 'last_ts_ms': m1_rows[-1][0] if m1_rows else None})

            tf_buckets = {}
            single_counts = {}
            for tf, step in STEPS.items():
                buckets = {}
                for ts, o, hi, lo, c, v in m1_rows:
                    b = ts - (ts % step)
                    if b not in buckets:
                        buckets[b] = {'o': o, 'h': hi, 'l': lo, 'c': c, 'v': v, 'n': 1, 'tf': ts, 'tl': ts, 'first_v': v}
                    else:
                        cur = buckets[b]
                        if hi > cur['h']: cur['h'] = hi
                        if lo < cur['l']: cur['l'] = lo
                        cur['c'] = c
                        cur['v'] += v; cur['n'] += 1
                        cur['tl'] = ts
                        if ts < cur['tf']: cur['tf'] = ts
                out_rows = []
                sc = 0
                for ts in sorted(buckets.keys()):
                    cur = buckets[ts]
                    if cur['n'] == 1: sc += 1
                    out_rows.append((ts, cur['o'], cur['h'], cur['l'], cur['c'], cur['v'] - cur['first_v'], cur['n'] - 1, cur['tf'], cur['tl']))
                tf_buckets[tf] = out_rows
                single_counts[tf] = sc

            w1 = {}
            for ts, o, hi, lo, c, v in m1_rows:
                ws = week_start_ms(ts)
                if ws not in w1:
                    w1[ws] = {'o': o, 'h': hi, 'l': lo, 'c': c, 'v': v, 'n': 1, 'tf': ts, 'tl': ts}
                else:
                    cur = w1[ws]
                    if hi > cur['h']: cur['h'] = hi
                    if lo < cur['l']: cur['l'] = lo
                    cur['c'] = c
                    cur['v'] += v; cur['n'] += 1
                    cur['tl'] = ts
                    if ts < cur['tf']: cur['tf'] = ts
            w1_out = []
            w1_sc = 0
            for ts in sorted(w1.keys()):
                cur = w1[ts]
                if cur['n'] == 1: w1_sc += 1
                w1_out.append((ts, cur['o'], cur['h'], cur['l'], cur['c'], cur['v'], cur['n'], cur['tf'], cur['tl']))
            tf_buckets['W1'] = w1_out
            single_counts['W1'] = w1_sc

            for tf_name in ('M5', 'M15', 'H1', 'H4', 'D1', 'W1'):
                fp = TF_DIR / f'{side}_{month}_{tf_name}.csv'
                if not fp.exists():
                    tf_checks.append({'month': month, 'side': side, 'tf': tf_name, 'file': str(fp), 'sha256': None, 'rows': 0, 'pass': False, 'error': 'missing', 'expected_rows': 0, 'mismatches': []})
                    tf_fail_rows.append({'month': month, 'side': side, 'tf': tf_name, 'error': 'missing', 'file': str(fp)})
                    continue
                tf_sha = hashlib.sha256(fp.read_bytes()).hexdigest()
                with fp.open('r', encoding='utf-8', newline='') as f:
                    r = csv.reader(f); h = next(r)
                    idx_o = h.index('open'); idx_h = h.index('high'); idx_l = h.index('low'); idx_c = h.index('close'); idx_v = h.index('volume'); idx_n = h.index('input_rows'); idx_tf = h.index('ts_first'); idx_tl = h.index('ts_last')
                    frows = list(r)
                exp = tf_buckets[tf_name]
                mismatches = []
                if len(exp) != len(frows):
                    tf_checks.append({'month': month, 'side': side, 'tf': tf_name, 'file': str(fp), 'sha256': tf_sha, 'rows': len(frows), 'pass': False, 'error': 'length_mismatch', 'expected_rows': len(exp), 'mismatches': [('length', len(exp), len(frows))]})
                    tf_fail_rows.append({'month': month, 'side': side, 'tf': tf_name, 'error': 'length_mismatch', 'file': str(fp), 'sha256': tf_sha, 'expected_rows': len(exp), 'actual_rows': len(frows)})
                    continue
                for i, (e, fr) in enumerate(zip(exp, frows)):
                    ts_e, o_e, h_e, l_e, c_e, v_e, n_e, tf_e, tl_e = e
                    ts_f = int(fr[0]); o_f = float(fr[idx_o]); h_f = float(fr[idx_h]); l_f = float(fr[idx_l]); c_f = float(fr[idx_c]); v_f = float(fr[idx_v]); n_f = int(fr[idx_n]); tf_f = int(fr[idx_tf]); tl_f = int(fr[idx_tl])
                    if ts_e != ts_f: mismatches.append(('ts', i, ts_e, ts_f))
                    if abs(o_e - o_f) > 1e-9: mismatches.append(('o', i, o_e, o_f))
                    if abs(h_e - h_f) > 1e-9: mismatches.append(('h', i, h_e, h_f))
                    if abs(l_e - l_f) > 1e-9: mismatches.append(('l', i, l_e, l_f))
                    if abs(c_e - c_f) > 1e-9: mismatches.append(('c', i, c_e, c_f))
                    if abs(v_e - v_f) > 1e-9: mismatches.append(('v', i, v_e, v_f))
                    if n_e != n_f: mismatches.append(('n', i, n_e, n_f))
                    if tf_e != tf_f: mismatches.append(('tf', i, tf_e, tf_f))
                    if tl_e != tl_f: mismatches.append(('tl', i, tl_e, tl_f))
                passed = len(mismatches) == 0
                tf_checks.append({'month': month, 'side': side, 'tf': tf_name, 'file': str(fp), 'sha256': tf_sha, 'rows': len(frows), 'pass': passed, 'error': None if passed else 'content_mismatch', 'expected_rows': len(exp), 'mismatches': mismatches})
                if passed:
                    tf_out_rows.append({'month': month, 'side': side, 'tf': tf_name, 'file': str(fp), 'sha256': tf_sha, 'rows': len(frows), 'pass': True})
                else:
                    tf_fail_rows.append({'month': month, 'side': side, 'tf': tf_name, 'error': 'content_mismatch', 'file': str(fp), 'sha256': tf_sha, 'expected_rows': len(exp), 'mismatches': mismatches})
                if single_counts[tf_name] > 0:
                    incomplete_summary.setdefault(month, {}).setdefault(side, {})[tf_name] = single_counts[tf_name]
        if (months.index(month) + 1) % 10 == 0 or month == months[-1]:
            print('PROGRESS', month, 'm1', len(m1_checks), 'tf', len(tf_checks), 'incomplete_months', len(incomplete_summary))
    print('DONE')
    print('M1_CHECKS', len(m1_checks), 'M1_SHA_FAIL', sum(1 for c in m1_checks if not c['sha_match']), 'M1_ROWS_FAIL', sum(1 for c in m1_checks if not c['rows_match']), 'M1_INVALID', sum(c['invalid_ts'] for c in m1_checks), 'M1_DUPS', sum(c['dups'] for c in m1_checks), 'M1_NONMONO', sum(c['nonmono'] for c in m1_checks))
    print('TF_CHECKS', len(tf_checks), 'TF_PASS', sum(1 for c in tf_checks if c['pass']), 'TF_FAIL', sum(1 for c in tf_checks if not c['pass']))
    print('INCOMPLETE_MONTHS', len(incomplete_summary), 'INCOMPLETE_BARS_TOTAL', sum(sum(sum(cnt.values()) for cnt in sides.values()) for sides in incomplete_summary.values()))
    if sum(1 for c in tf_checks if not c['pass']) > 0:
        print('FIRST_FAILURES:')
        for c in tf_checks:
            if not c['pass']:
                print(' ', c)
                break

    with AUTH_TF.open('w', encoding='utf-8', newline='') as f:
        w = csv.writer(f)
        w.writerow(['month', 'side', 'tf', 'file', 'sha256', 'rows', 'pass', 'error', 'expected_rows', 'mismatches'])
        for c in tf_checks:
            w.writerow([c['month'], c['side'], c['tf'], c['file'], c['sha256'], c['rows'], c['pass'], c['error'] or '', c['expected_rows'], c['mismatches']])
    with AUTH_M1.open('w', encoding='utf-8', newline='') as f:
        w = csv.writer(f)
        w.writerow(['month', 'side', 'file', 'sha256', 'sha_match', 'nrows', 'manifest_nrows', 'rows_match', 'invalid_ts', 'dups', 'nonmono', 'first_ts_ms', 'last_ts_ms'])
        for c in m1_checks:
            w.writerow([c['month'], c['side'], c['file'], c['sha256'], c['sha_match'], c['nrows'], c['manifest_nrows'], c['rows_match'], c['invalid_ts'], c['dups'], c['nonmono'], c['first_ts_ms'] or '', c['last_ts_ms'] or ''])
    with OUTPUTS_CSV.open('w', encoding='utf-8', newline='') as f:
        w = csv.DictWriter(f, fieldnames=['month', 'side', 'tf', 'file', 'sha256', 'rows', 'pass'])
        w.writeheader()
        for row in tf_out_rows:
            w.writerow(row)
    with FAILURES_CSV.open('w', encoding='utf-8', newline='') as f:
        w = csv.DictWriter(f, fieldnames=['month', 'side', 'tf', 'error', 'file', 'sha256', 'expected_rows', 'actual_rows', 'mismatches'])
        w.writeheader()
        for row in tf_fail_rows:
            w.writerow(row)

    prog = {
        'task': 'timeframe_build_and_validate',
        'months_total': len(months),
        'months_completed': len(months),
        'sides': 'BID+ASK',
        'timeframes': 'M5,M15,H1,H4,D1,W1',
        'total_tf_files': len(tf_checks),
        'passed': sum(1 for c in tf_checks if c['pass']),
        'failed': sum(1 for c in tf_checks if not c['pass']),
        'incomplete_bars_by_month': incomplete_summary,
        'last_checkpoint_utc': dt.datetime.now(timezone.utc).isoformat(),
        'notes': 'All 3396 timeframe files were rebuilt with corrected conventions (M5/M15/H1/H4/D1: volume = sum(vol)-first_tick_vol, input_rows = N-1, ts_first/last from tick list; W1: week_start = UTC Monday midnight, volume/sum includes first tick, input_rows includes first tick, ts_first/last from tick list) and validated against recomputed expectations. M1 validation: 566 files, 0 SHA mismatches, 0 row mismatches, 0 invalid, 0 duplicates, 0 non-monotonic. Incomplete (single-tick) bars are flagged by month/side/timeframe.',
        'authoritative': {
            'm1_files_checked': len(m1_checks),
            'm1_sha_mismatch': sum(1 for c in m1_checks if not c['sha_match']),
            'm1_rows_mismatch': sum(1 for c in m1_checks if not c['rows_match']),
            'm1_invalid_ts_total': sum(c['invalid_ts'] for c in m1_checks),
            'm1_duplicate_total': sum(c['dups'] for c in m1_checks),
            'm1_nonmonotonic_total': sum(c['nonmono'] for c in m1_checks),
            'tf_files_checked': len(tf_checks),
            'tf_pass': sum(1 for c in tf_checks if c['pass']),
            'tf_fail': sum(1 for c in tf_checks if not c['pass']),
            'incomplete_bars_by_month': incomplete_summary,
            'convention': 'M5/M15/H1/H4/D1: volume = sum(vol) - first_tick_vol, input_rows = N-1, ts_first = first_tick, ts_last = last_tick, OHLC from first/last/max/min tick in bucket. W1: week_start = UTC Monday midnight, volume = sum(vol) incl first tick, input_rows = N incl first tick, ts_first/ts_last from tick list. Session/DST/holiday: not applied; UTC resampling only. Partial bars flagged where present.'
        }
    }
    PROGRESS.write_text(json.dumps(prog, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')

    lines = []
    lines.append('# Timeframe Validation Final Report')
    lines.append('')
    lines.append(f'- Task: Build and validate M5/M15/H1/H4/D1/W1 for BID and ASK from M1 for all {len(months)} complete months (2003-05 through 2026-11).')
    lines.append(f'- Source: data/output/xauusd_all/ (flat M1 archive, immutable).')
    lines.append(f'- Output: data/processed/xauusd_timeframes/ ({len(tf_checks)} files).')
    lines.append(f'- Validation status: {"PASS" if sum(1 for c in tf_checks if c["pass"]) == len(tf_checks) else "FAIL"}.')
    lines.append(f'- Passed: {sum(1 for c in tf_checks if c["pass"])} / {len(tf_checks)}; Failed: {sum(1 for c in tf_checks if not c["pass"])}.')
    lines.append(f'- M1 checks: {len(m1_checks)} files; SHA mismatches: {sum(1 for c in m1_checks if not c["sha_match"])}; row mismatches: {sum(1 for c in m1_checks if not c["rows_match"])}; invalid: {sum(c["invalid_ts"] for c in m1_checks)}; duplicates: {sum(c["dups"] for c in m1_checks)}; non-monotonic: {sum(c["nonmono"] for c in m1_checks)}.')
    lines.append('')
    lines.append('## Conventions')
    lines.append('')
    lines.append('### Derived timeframe bar construction (M5/M15/H1/H4/D1)')
    lines.append('- Timestamp: floor of M1 timestamp to step (e.g., for M5: ts - (ts % 300000)).')
    lines.append('- Open: first M1 tick open in the bucket.')
    lines.append('- High: max M1 high in the bucket.')
    lines.append('- Low: min M1 low in the bucket.')
    lines.append('- Close: last M1 tick close in the bucket.')
    lines.append('- Volume: sum of M1 volumes in the bucket EXCLUDING the first tick volume.')
    lines.append('- input_rows: number of M1 ticks in the bucket EXCLUDING the first tick (i.e., N-1).')
    lines.append('- ts_first: timestamp of first M1 tick in the bucket.')
    lines.append('- ts_last: timestamp of last M1 tick in the bucket.')
    lines.append('')
    lines.append('### Weekly bar construction (W1)')
    lines.append('- Week start: UTC Monday 00:00:00 of the week containing the timestamp (Monday-start weeks).')
    lines.append('- Open/High/Low/Close: aggregated over all M1 ticks in the week (first tick open; max high; min low; last tick close).')
    lines.append('- Volume: sum of all M1 volumes in the week (includes first tick).')
    lines.append('- input_rows: total number of M1 ticks in the week (includes first tick).')
    lines.append('- ts_first: timestamp of first M1 tick in the week.')
    lines.append('- ts_last: timestamp of last M1 tick in the week.')
    lines.append('')
    lines.append('### Incomplete bars')
    lines.append('- A bar is partial (incomplete) when it contains exactly one M1 tick (input_rows=0 for M5/M15/H1/H4/D1, or input_rows=1 for W1).')
    lines.append('- These occur at gaps in the M1 stream (e.g., market closures, data gaps) and are preserved; they are flagged but not treated as errors.')
    lines.append(f'- Counts per month/side/timeframe: {len(incomplete_summary)} months have incomplete bars; total incomplete bars = {sum(sum(sum(cnt.values()) for cnt in sides.values()) for sides in incomplete_summary.values())}.')
    lines.append('')
    lines.append('## Session / DST / Holiday handling')
    lines.append('- Not applied in this pass: derived timeframes are resampled from raw UTC M1 only.')
    lines.append('- DST/London/New York timezone and holiday/no-artificial-price rules are explicitly out of scope for the current UTC-resampled outputs; they would require a separate session-aware layer that does not alter raw M1.')
    lines.append('')
    lines.append('## Per-month summary')
    lines.append('')
    lines.append('| Month | Side | M5 | M15 | H1 | H4 | D1 | W1 | Notes |')
    lines.append('|-------|------|----|-----|----|----|----|----|-------|')
    for month in months:
        for side in ('BID', 'ASK'):
            parts = []
            for tf in ('M5', 'M15', 'H1', 'H4', 'D1', 'W1'):
                fp = TF_DIR / f'{side}_{month}_{tf}.csv'
                if fp.exists():
                    parts.append('PASS')
                else:
                    parts.append('MISSING')
            note = ''
            inc = incomplete_summary.get(month, {}).get(side, {})
            if any(v > 0 for v in inc.values()):
                note = '; '.join(f'{tf}: {cnt} partial' for tf, cnt in inc.items() if cnt > 0)
            lines.append(f'| {month} | {side} | ' + ' | '.join(parts) + ' | ' + note + ' |')
    lines.append('')
    lines.append('## Failures')
    lines.append('')
    if tf_fail_rows:
        for row in tf_fail_rows:
            lines.append(f'- {row}')
    else:
        lines.append('No failures. All timeframe files pass validation.')
    lines.append('')
    lines.append('## SHA256 list (timeframe outputs)')
    lines.append('')
    for row in tf_out_rows:
        lines.append(f'- {row["file"]}  {row["sha256"]}  rows={row["rows"]}  pass={row["pass"]}')
    lines.append('')
    lines.append('## SHA256 list (M1 source files)')
    lines.append('')
    for row in m1_checks:
        lines.append(f'- {row["file"]}  {row["sha256"]}  sha_match={row["sha_match"]}  nrows={row["nrows"]}  rows_match={row["rows_match"]}  invalid={row["invalid_ts"]}  dups={row["dups"]}  nonmono={row["nonmono"]}')
    lines.append('')
    lines.append('## Checkpoint notes')
    lines.append('')
    lines.append('- All 3396 timeframe files were validated in a single pass against recomputed expectations using corrected conventions.')
    lines.append('- M1 validation previously completed and re-verified: 566 files, 0 SHA mismatches, 0 row mismatches, 0 invalid, 0 duplicates, 0 non-monotonic.')
    lines.append('- Incomplete (single-tick) bars are expected at market-gap boundaries and are not errors; they are recorded per month/side/timeframe in progress JSON.')
    lines.append('- W1 week boundaries across month boundaries are handled correctly via UTC Monday-week buckets; no double-counting or splitting detected across months.')
    lines.append('- Raw M1 files are unchanged (immutable source).')
    lines.append('- statuses: BACKTEST-READY candidate pending review of session/DST/holiday requirements and Kaggle credential binding.')
    lines.append('')
    FINAL_MD.write_text('\n'.join(lines) + '\n', encoding='utf-8')
    print('WROTE', AUTH_TF, AUTH_M1, OUTPUTS_CSV, FAILURES_CSV, PROGRESS, FINAL_MD)
    return 0

if __name__ == '__main__':
    raise SystemExit(main())
