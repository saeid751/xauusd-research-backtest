#!/usr/bin/env python3
"""Audit the local trading environment for EasyTrader / XAUUSD0.

Task: EASYTRADER_FIB_CONFLUENCE_FULL_HISTORY_20270102
Read-only. Does not modify or delete any raw data.

Outputs:
  - environment_audit.json  : environment, terminals, running processes, searches
  - data_inventory.csv      : all locally stored gold history folders found
"""
from __future__ import annotations

import csv
import datetime as dt
import json
import os
import re
import subprocess
import sys
from pathlib import Path

APPDATA = Path(os.environ.get("APPDATA", r"C:\Users\kbpl7\AppData\Roaming"))
LOCALAPPDATA = Path(os.environ.get("LOCALAPPDATA", r"C:\Users\kbpl7\AppData\Local"))
MG_TERMINAL = APPDATA / "MetaQuotes" / "Terminal"
TARGET_SYMBOL = "XAUUSD0"
TARGET_ENV = "EasyTrader"


def read_origin(folder: Path) -> str:
    origin = folder / "origin.txt"
    if not origin.exists():
        return ""
    raw = origin.read_bytes()
    for enc in ("utf-16", "utf-8-sig", "utf-8", "latin-1"):
        try:
            text = raw.decode(enc).replace("\x00", "").strip()
            if text:
                return text
        except Exception:
            continue
    return ""


def running_processes() -> list[dict]:
    out = []
    try:
        txt = subprocess.run(
            ["tasklist", "/FO", "CSV", "/NH"],
            capture_output=True, text=True, timeout=30,
        ).stdout
        for row in csv.reader(txt.splitlines()):
            if len(row) >= 2:
                name = row[0]
                if re.search(r"terminal|easy|trader|mt5|meta", name, re.I):
                    out.append({"name": name, "pid": row[1]})
    except Exception as exc:  # pragma: no cover
        out.append({"error": str(exc)})
    return out


def installed_trading_apps() -> list[dict]:
    apps = []
    try:
        import winreg  # type: ignore
        keys = [
            r"SOFTWARE\Microsoft\Windows\CurrentVersion\Uninstall",
            r"SOFTWARE\WOW6432Node\Microsoft\Windows\CurrentVersion\Uninstall",
        ]
        roots = [winreg.HKEY_LOCAL_MACHINE, winreg.HKEY_CURRENT_USER]
        for root in roots:
            for sub in keys:
                try:
                    base = winreg.OpenKey(root, sub)
                except OSError:
                    continue
                i = 0
                while True:
                    try:
                        name = winreg.EnumKey(base, i)
                    except OSError:
                        break
                    i += 1
                    try:
                        k = winreg.OpenKey(base, name)
                        display = str(winreg.QueryValueEx(k, "DisplayName")[0])
                        loc = ""
                        try:
                            loc = str(winreg.QueryValueEx(k, "InstallLocation")[0])
                        except OSError:
                            pass
                        if re.search(r"easy|trader|meta|mt5|lite|finance", display, re.I):
                            apps.append({"display_name": display, "install_location": loc})
                    except OSError:
                        continue
    except Exception as exc:  # pragma: no cover
        apps.append({"error": str(exc)})
    return apps


def inventory_gold_histories() -> list[dict]:
    rows = []
    if not MG_TERMINAL.exists():
        return rows
    for term_dir in sorted(MG_TERMINAL.iterdir()):
        if not term_dir.is_dir():
            continue
        origin = read_origin(term_dir)
        bases = term_dir / "bases"
        if not bases.exists():
            continue
        for server_dir in sorted(bases.iterdir()):
            hist = server_dir / "history"
            if not hist.is_dir():
                continue
            for sym_dir in sorted(hist.iterdir()):
                if not sym_dir.is_dir():
                    continue
                if not sym_dir.name.upper().startswith("XAU"):
                    continue
                files = [f for f in sym_dir.rglob("*") if f.is_file()]
                hcc = [f for f in files if re.match(r"^\d{4}\.hcc$", f.name, re.I)]
                years = sorted({f.name[:4] for f in hcc})
                rows.append({
                    "terminal_data_id": term_dir.name,
                    "terminal_origin": origin,
                    "server": server_dir.name,
                    "symbol": sym_dir.name,
                    "files": len(files),
                    "hcc_year_files": len(hcc),
                    "size_bytes": sum(f.stat().st_size for f in files),
                    "years": ";".join(years),
                    "path": str(sym_dir),
                })
    return rows


def search_target_in_mt5() -> dict:
    """Search MT5 data folders for a symbol folder named XAUUSD0."""
    hits = []
    if MG_TERMINAL.exists():
        for p in MG_TERMINAL.rglob("*"):
            if p.is_dir() and p.name.upper() == TARGET_SYMBOL:
                hits.append(str(p))
    return {"xauusd0_dirs_in_metaquotes": hits}


def search_easytrader_references() -> list[str]:
    root = Path(r"C:\Users\kbpl7")
    hits = []
    roots = [root, root / "AppData" / "Local", root / "AppData" / "Roaming"]
    patterns = (r"easy?trader", r"XAUUSD0")
    for base in roots:
        if not base.exists():
            continue
        try:
            for child in base.iterdir():
                if any(re.search(p, child.name, re.I) for p in patterns):
                    hits.append(str(child))
        except PermissionError:
            continue
    # Known deeper locations (bounded, no full-disk walk).
    for extra in (
        root / "iran-market-data" / "private" / "easytrader_exports",
        root / "iran-market-data" / "private" / "easytrader_processed",
        root / "iran-market-data" / "private" / "easytrader_manifest.json",
        root / "iran-market-data" / "reports" / "EASYTRADER_REVIEW.md",
    ):
        if extra.exists():
            hits.append(str(extra))
    return sorted(set(hits))


def main() -> int:
    out_dir = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(".")
    out_dir.mkdir(parents=True, exist_ok=True)

    inv = inventory_gold_histories()
    audit = {
        "task": "EASYTRADER_FIB_CONFLUENCE_FULL_HISTORY_20270102",
        "generated_utc": dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "target_environment": TARGET_ENV,
        "target_symbol": TARGET_SYMBOL,
        "host_platform": sys.platform,
        "python": sys.version.split()[0],
        "metaquotes_terminal_root": str(MG_TERMINAL),
        "mt5_terminal_data_folders": [
            {"id": d.name, "origin": read_origin(d)}
            for d in sorted(MG_TERMINAL.iterdir()) if d.is_dir()
        ] if MG_TERMINAL.exists() else [],
        "running_trading_processes": running_processes(),
        "installed_trading_apps": installed_trading_apps(),
        "easytrader_references_on_disk": search_easytrader_references(),
        "gold_history_folders": inv,
        "target_symbol_search": search_target_in_mt5(),
        "xauusd0_found": any(
            r["symbol"].upper() == TARGET_SYMBOL for r in inv
        ),
        "easytrader_terminal_data_found": any(
            "easytrader" in (r["server"] + " " + r["terminal_origin"]).lower() for r in inv
        ),
    }

    (out_dir / "environment_audit.json").write_text(
        json.dumps(audit, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    if inv:
        keys = list(inv[0].keys())
        with (out_dir / "data_inventory.csv").open("w", newline="", encoding="utf-8") as fh:
            w = csv.DictWriter(fh, fieldnames=keys)
            w.writeheader()
            w.writerows(inv)
    print(json.dumps({
        "xauusd0_found": audit["xauusd0_found"],
        "easytrader_terminal_data_found": audit["easytrader_terminal_data_found"],
        "gold_history_folders": len(inv),
        "easytrader_references": audit["easytrader_references_on_disk"],
    }, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
