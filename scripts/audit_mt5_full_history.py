#!/usr/bin/env python3
"""Full read-only audit of all 188 monthly M1 CSVs for XAUUSD_l (LiteFinance MT5)."""
from __future__ import annotations
import json, hashlib
from pathlib import Path
from datetime import timedelta
import pandas as pd

BASE = Path("C:/Users/kbpl7/AppData/Local/MT5HistoryAudit")
DATA_DIR = BASE / "FULL_BACKTEST_20261225T114909Z" / "monthly_data"
OUT = BASE / "FULL_HISTORY_AUDIT_20261225"
OUT.mkdir(parents=True, exist_ok=True)

US_HOLIDAYS = {"2011-01-17","2011-02-21","2011-05-30","2011-07-04","2011-09-05","2011-11-24","2011-12-26","2012-01-02","2012-01-16","2012-02-20","2012-05-28","2012-07-04","2012-09-03","2012-11-22","2012-12-25","2013-01-01","2013-01-21","2013-02-18","2013-05-27","2013-07-04","2013-09-02","2013-11-28","2013-12-25","2014-01-01","2014-01-20","2014-02-17","2014-05-26","2014-07-04","2014-09-01","2014-11-27","2014-12-25","2015-01-01","2015-01-19","2015-02-16","2015-05-25","2015-07-03","2015-09-07","2015-11-26","2015-12-25","2016-01-01","2016-01-18","2016-02-15","2016-05-30","2016-07-04","2016-09-05","2016-11-24","2016-12-26","2017-01-02","2017-01-16","2017-02-20","2017-05-29","2017-07-04","2017-09-04","2017-11-23","2017-12-25","2018-01-01","2018-01-15","2018-02-19","2018-05-28","2018-07-04","2018-09-03","2018-11-22","2018-12-25","2019-01-01","2019-01-21","2019-02-18","2019-05-27","2019-07-04","2019-09-02","2019-11-28","2019-12-25","2020-01-01","2020-01-20","2020-02-17","2020-05-25","2020-07-03","2020-09-07","2020-11-26","2020-12-25","2021-01-01","2021-01-18","2021-02-15","2021-05-31","2021-07-05","2021-09-06","2021-11-25","2021-12-24","2022-01-17","2022-02-21","2022-05-30","2022-07-04","2022-09-05","2022-11-24","2022-12-26","2023-01-02","2023-01-16","2023-02-20","2023-05-29","2023-07-04","2023-09-04","2023-11-23","2023-12-25","2024-01-01","2024-01-15","2024-02-19","2024-05-27","2024-07-04","2024-09-02","2024-11-28","2024-12-25","2025-01-01","2025-01-20","2025-02-17","2025-05-26","2025-07-04","2025-09-01","2025-11-27","2025-12-25","2026-01-01","2026-01-19","2026-02-16","2026-05-25","2026-07-03","2026-09-07","2026-11-26","2026-12-25"}

def sha256_file(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for chunk in iter(lambda: f.read(1024*1024), b""):
            h.update(chunk)
    return h.hexdigest()

def classify_gap(from_ts, to_ts):
    dur_h = (to_ts - from_ts).total_seconds() / 3600.0
    from_dow = from_ts.weekday()
    to_dow = to_ts.weekday()
    if from_dow >= 4 and (to_dow == 6 or to_dow <= 1) and dur_h >= 24:
        return "WEEKEND"
    if from_dow == 4 and dur_h >= 40:
        return "WEEKEND"
    if from_dow == 5 and dur_h >= 24:
        return "WEEKEND"
    if from_dow == 4 and to_dow == 6 and dur_h >= 24:
        return "WEEKEND"
    d = from_ts.date() + timedelta(days=1)
    while d < to_ts.date():
        if d.isoformat() in US_HOLIDAYS:
            return "HOLIDAY"
        d += timedelta(days=1)
    if from_ts.date().isoformat() in US_HOLIDAYS or to_ts.date().isoformat() in US_HOLIDAYS:
        return "HOLIDAY"
    if dur_h < 3:
        return "SESSION_BREAK"
    if dur_h >= 20 and dur_h <= 26:
        return "DAILY_CLOSURE"
    if dur_h > 168:
        return "UNEXPLAINED_LONG"
    if dur_h > 24:
        return "UNEXPLAINED_MULTI_DAY"
    return "UNEXPLAINED"

files = sorted(DATA_DIR.glob("M1_*.csv"))
print(f"Found {len(files)} monthly files")

all_months = []
all_gaps = []

for fpath in files:
    month = fpath.stem.replace("M1_", "").replace("_", "-")
    df = pd.read_csv(fpath, encoding="utf-8-sig")
    ts = pd.to_datetime(df["time"].astype("int64"), unit="s", utc=True)
    rows = len(df)
    first = ts.min()
    last = ts.max()
    gaps_60 = gaps_300 = gaps_3600 = gaps_86400 = 0
    max_gap_s = 0
    gap_list = []
    for i in range(1, len(ts)):
        d = (ts.iloc[i] - ts.iloc[i-1]).total_seconds()
        if d > 60: gaps_60 += 1
        if d > 300: gaps_300 += 1
        if d > 3600:
            gaps_3600 += 1
            gap_list.append((ts.iloc[i-1], ts.iloc[i], d))
        if d > 86400: gaps_86400 += 1
        if d > max_gap_s: max_gap_s = d
    class_counts = {}
    for from_ts, to_ts, dur_s in gap_list:
        cls = classify_gap(from_ts.to_pydatetime(), to_ts.to_pydatetime())
        class_counts[cls] = class_counts.get(cls, 0) + 1
        all_gaps.append({"month": month, "from_utc": from_ts.isoformat(), "to_utc": to_ts.isoformat(), "duration_hours": round(dur_s/3600, 4), "classification": cls})
    df["_date"] = ts.dt.date.astype(str)
    per_day = {}
    for date, g in df.groupby("_date"):
        per_day[date] = len(g)
    anomalous = rows < 15000 or sum(v for k,v in class_counts.items() if k.startswith('UNEXPLAINED')) > 5
    month_info = {"month": month, "file": fpath.name, "rows": rows, "first_utc": first.isoformat(), "last_utc": last.isoformat(), "sha256": sha256_file(fpath), "gaps_over_60s": gaps_60, "gaps_over_5m": gaps_300, "gaps_over_1h": gaps_3600, "gaps_over_1d": gaps_86400, "max_gap_hours": round(max_gap_s/3600, 4), "gap_classification_counts": class_counts, "unexplained_gaps": sum(v for k,v in class_counts.items() if k.startswith("UNEXPLAINED")), "trading_days": len(per_day), "min_daily_rows": min(per_day.values()) if per_day else 0, "max_daily_rows": max(per_day.values()) if per_day else 0, "anomalous": anomalous, "per_day_rows": per_day}
    all_months.append(month_info)
    if anomalous:
        print(f"ANOMALOUS: {month} rows={rows} gaps>1h={gaps_3600} maxgap={round(max_gap_s/3600,1)}h")

total_rows = sum(m["rows"] for m in all_months)
total_gaps_1h = sum(m["gaps_over_1h"] for m in all_months)
unexplained_total = sum(m["unexplained_gaps"] for m in all_months)
gap_class_totals = {}
for g in all_gaps:
    gap_class_totals[g["classification"]] = gap_class_totals.get(g["classification"], 0) + 1
anomalous_months = [m["month"] for m in all_months if m["anomalous"]]

report = {"audit": "full_mt5_history_audit", "date_utc": "2026-12-25", "source": str(DATA_DIR), "files_found": len(files), "files_read": len(all_months), "total_rows": total_rows, "date_range": f"{all_months[0]['month']} to {all_months[-1]['month']}", "total_gaps_over_1h": total_gaps_1h, "unexplained_gaps_total": unexplained_total, "gap_classification_totals": gap_class_totals, "anomalous_months_count": len(anomalous_months), "anomalous_months": anomalous_months, "monthly": all_months, "gap_ledger": all_gaps}

json_path = OUT / "full_history_audit.json"
json_path.write_text(json.dumps(report, ensure_ascii=False, indent=2, default=str), encoding="utf-8")

md_lines = ["# Full MT5 History Audit - XAUUSD_l", "", f"Generated: 2026-12-25", f"Files: {len(files)} monthly CSVs", f"Total rows: {total_rows:,}", f"Date range: {all_months[0]['month']} to {all_months[-1]['month']}", f"Total gaps >1h: {total_gaps_1h}", f"Unexplained gaps: {unexplained_total}", "", "## Gap classification totals", ""]
for cls, cnt in sorted(gap_class_totals.items(), key=lambda x: -x[1]):
    md_lines.append(f"- {cls}: {cnt}")
md_lines += ["", "## Anomalous months", ""]
for m in anomalous_months:
    mi = next(x for x in all_months if x["month"]==m)
    md_lines.append(f"- {m}: rows={mi['rows']:,}, gaps>1h={mi['gaps_over_1h']}, maxgap={mi['max_gap_hours']}h, unexplained={mi['unexplained_gaps']}")
md_lines += ["", "## Monthly summary", "", "| Month | Rows | Gaps>1h | Unexpl | MaxGap(h) | Anomalous |", "|---|---:|---:|---:|---:|---|"]
for m in all_months:
    md_lines.append(f"| {m['month']} | {m['rows']:,} | {m['gaps_over_1h']} | {m['unexplained_gaps']} | {m['max_gap_hours']} | {'YES' if m['anomalous'] else ''} |")

md_path = OUT / "full_history_audit.md"
md_path.write_text("\n".join(md_lines) + "\n", encoding="utf-8")

print(f"\nDONE: {len(files)} files, {total_rows:,} rows, {total_gaps_1h} gaps>1h, {unexplained_total} unexplained, {len(anomalous_months)} anomalous months")
print(f"Gap classes: {gap_class_totals}")
print(f"Report: {json_path}")
print(f"Anomalous: {anomalous_months}")
