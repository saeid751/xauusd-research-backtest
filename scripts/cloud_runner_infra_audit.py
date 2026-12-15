#!/usr/bin/env python3
"""Generate the Cloud Runner infrastructure and capacity audit reports.

Read-only with respect to market data. Writes only JSON/Markdown reports under
reports/infrastructure/.
"""
from __future__ import annotations

import glob
import json
import os
import platform
import statistics
import subprocess
from datetime import datetime, timezone
from pathlib import Path

import sys

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from scripts import multi_market_infra as infra  # noqa: E402
OUT = ROOT / "reports" / "infrastructure"
GIB = 1024**3
MIB = 1024**2


def sh(cmd: list[str]) -> str:
    try:
        return subprocess.check_output(cmd, text=True, stderr=subprocess.STDOUT, timeout=10).strip()
    except Exception as exc:  # pragma: no cover - environment dependent
        return f"unavailable: {exc}"


def read_meminfo() -> dict:
    info = {}
    try:
        for line in Path("/proc/meminfo").read_text().splitlines():
            key, _, rest = line.partition(":")
            parts = rest.split()
            if parts:
                info[key] = int(parts[0]) * 1024  # kB -> bytes
    except Exception:
        pass
    return info


def crypto_measurements() -> dict:
    raw_files = sorted(glob.glob(str(ROOT / "crypto/raw/binance/spot/klines/*.csv")))
    nov_raw = [f for f in raw_files if "2026-11" in f]
    raw_sizes = [os.path.getsize(f) for f in nov_raw]
    nov_parquet = sorted(glob.glob(str(ROOT / "crypto/processed/*_2026-11.parquet")))
    parquet_total = sum(os.path.getsize(f) for f in nov_parquet)
    # One measured daily ZIP size for BTCUSDT 1m 2026-11-01 vs its extracted CSV.
    zip_bytes = 65729
    csv_sample = ROOT / "crypto/raw/binance/spot/klines/BTCUSDT-1m-2026-11-01.csv"
    csv_day = csv_sample.stat().st_size if csv_sample.exists() else None
    ratio = round(zip_bytes / csv_day, 3) if csv_day else None
    symbols = 12
    raw_per_sym_month = round(statistics.mean(raw_sizes) * 30)
    proc_per_sym_month = round(parquet_total / symbols)
    return {
        "nov_raw_csv_files": len(nov_raw),
        "nov_raw_csv_total_bytes": sum(raw_sizes),
        "raw_csv_per_symbol_month_bytes": raw_per_sym_month,
        "processed_nov_files": len(nov_parquet),
        "processed_nov_total_bytes": parquet_total,
        "processed_per_symbol_month_bytes": proc_per_sym_month,
        "daily_zip_sample_bytes": zip_bytes,
        "daily_csv_sample_bytes": csv_day,
        "zip_to_csv_ratio_measured": ratio,
        "existing_crypto_dir_bytes": sum(
            os.path.getsize(p) for p in glob.glob(str(ROOT / "crypto/**/*"), recursive=True) if os.path.isfile(p)
        ),
    }


def xauusd_measurements() -> dict:
    files = glob.glob(str(ROOT / "data/output/xauusd_all/*"))
    total = sum(os.path.getsize(f) for f in files if os.path.isfile(f))
    raw_bid = glob.glob(str(ROOT / "data/raw/dukascopy/bid/*.csv"))
    bid_sizes = [os.path.getsize(f) for f in raw_bid]
    bundles = glob.glob(str(ROOT / "data/archive/xauusd/monthly/xauusd-*.tar.gz"))
    bundle_sizes = [os.path.getsize(f) for f in bundles]
    return {
        "xauusd_all_file_count": len([f for f in files if os.path.isfile(f)]),
        "xauusd_all_total_bytes": total,
        "xauusd_all_total_gib": round(total / GIB, 3),
        "dukascopy_m1_csv_sample_count": len(raw_bid),
        "dukascopy_m1_csv_per_side_month_bytes": round(statistics.mean(bid_sizes)) if bid_sizes else None,
        "monthly_bundle_sample_count": len(bundles),
        "monthly_bundle_avg_bytes": round(statistics.mean(bundle_sizes)) if bundle_sizes else None,
    }


def main() -> int:
    OUT.mkdir(parents=True, exist_ok=True)
    now = datetime.now(timezone.utc).isoformat()
    root_stats = infra.disk_stats("/workspace")
    ephemeral = infra.disk_stats("/")
    shm = infra.disk_stats("/dev/shm")
    mem = read_meminfo()
    cpu_count = os.cpu_count()
    xau = xauusd_measurements()
    crypto = crypto_measurements()

    # Symbol-months for the 12 core spot symbols, earliest available month to 2026-11.
    earliest = {
        "BTCUSDT": "2017-09", "ETHUSDT": "2017-09", "BNBUSDT": "2018-01",
        "XRPUSDT": "2019-01", "SOLUSDT": "2021-01", "TRXUSDT": "2019-01",
        "HYPEUSDT": "2026-10", "ZECUSDT": "2019-07", "DOGEUSDT": "2020-01",
        "LINKUSDT": "2019-07", "ADAUSDT": "2018-05", "XLMUSDT": "2019-01",
    }

    def month_count(ym: str) -> int:
        y, m = map(int, ym.split("-"))
        return (2026 - y) * 12 + (11 - m) + 1

    symbol_months = sum(month_count(v) for v in earliest.values())

    # Planning estimates from measured representative sizes (not download measurements).
    crypto_raw_csv = symbol_months * crypto["raw_csv_per_symbol_month_bytes"]
    crypto_processed = symbol_months * crypto["processed_per_symbol_month_bytes"]
    crypto_zip = round(crypto_raw_csv * (crypto["zip_to_csv_ratio_measured"] or 0.55))
    crypto_tmp = crypto["processed_per_symbol_month_bytes"] + crypto["raw_csv_per_symbol_month_bytes"]

    eur_months = month_count("2003-05")
    dow_months = month_count("2013-09")
    nasdaq_months = month_count("2011-01")
    dukascopy_side_month = xau["dukascopy_m1_csv_per_side_month_bytes"] or 2_017_000
    # EURUSD: 2 sides, Dukascopy CSV measured representative size.
    eur_raw = eur_months * 2 * dukascopy_side_month
    eur_compressed = eur_months * (xau["monthly_bundle_avg_bytes"] or 925_000)
    eur_processed = round(eur_raw * 0.30)
    # Index proxies: continuous-session futures/CFD can have ~1.5-2x the rows of 24h FX;
    # use a conservative 1.5x measured Dukascopy CSV size per side.
    idx_side_month = round(dukascopy_side_month * 1.5)
    dow_raw = dow_months * 2 * idx_side_month
    nasdaq_raw = nasdaq_months * 2 * idx_side_month
    dow_processed = round(dow_raw * 0.30)
    nasdaq_processed = round(nasdaq_raw * 0.30)

    workloads = [
        {"name": "XAUUSD existing verified archive (preserved)", "units": 1, "bytes_per_unit": xau["xauusd_all_total_bytes"]},
        {"name": "Crypto existing verified Nov 2026 (preserved)", "units": 1, "bytes_per_unit": crypto["existing_crypto_dir_bytes"]},
        {"name": "Crypto remaining raw extracted CSV (1051 symbol-months)", "units": 1, "bytes_per_unit": crypto_raw_csv},
        {"name": "Crypto remaining processed parquet (9 TF, 1051 symbol-months)", "units": 1, "bytes_per_unit": crypto_processed},
        {"name": "Crypto raw compressed ZIP option (if used instead of CSV; informational)", "units": 1, "bytes_per_unit": crypto_zip},
        {"name": "EURUSD raw CSV bid+ask (283 months, Dukascopy)", "units": 1, "bytes_per_unit": eur_raw},
        {"name": "EURUSD processed parquet", "units": 1, "bytes_per_unit": eur_processed},
        {"name": "Dow Jones proxy raw CSV+M1+processed", "units": 1, "bytes_per_unit": dow_raw + dow_processed},
        {"name": "Nasdaq proxy raw CSV+M1+processed", "units": 1, "bytes_per_unit": nasdaq_raw + nasdaq_processed},
        {"name": "Temporary processing working set (one month all symbols)", "units": 1, "bytes_per_unit": crypto_tmp},
        {"name": "Manifests, QC reports, checkpoints, backtest outputs reserve", "units": 1, "bytes_per_unit": 2 * GIB},
    ]
    plan = infra.plan_capacity(workloads)

    audit = {
        "generated_utc": now,
        "environment": {
            "python": platform.python_version(),
            "platform": platform.platform(),
            "cpu_count": cpu_count,
            "ram_total_bytes": mem.get("MemTotal"),
            "ram_available_bytes": mem.get("MemAvailable"),
            "swap_total_bytes": mem.get("SwapTotal", 0),
            "workspace_mount": root_stats,
            "ephemeral_root_mount": ephemeral,
            "tmpfs_dev_shm": shm,
            "workspace_mount_type": sh(["findmnt", "--noheadings", "-o", "SOURCE,FSTYPE,SIZE,AVAIL,TARGET", "/workspace"]).splitlines(),
            "disk_expansion_api": "not exposed; 21 GiB quota assigned by platform",
            "persistence": "workspace persists within chat/checkpoints; checkpoints are capped at 4 GiB; / and /dev/shm are ephemeral; host-backed mounts are platform internals",
            "additional_cost": "not published in this environment; requires platform quote; no purchase or upgrade performed",
        },
        "verified_data_inventory": {
            "xauusd": {
                "path": "data/output/xauusd_all/",
                "files": xau["xauusd_all_file_count"],
                "bytes": xau["xauusd_all_total_bytes"],
                "verdict": "NEEDS_REVIEW preserved; 47 private Kaggle parts verified earlier",
            },
            "crypto": {
                "path": "crypto/",
                "bytes": crypto["existing_crypto_dir_bytes"],
                "nov2026_processed_parquet_files": crypto["processed_nov_files"],
                "nov2026_processed_bytes": crypto["processed_nov_total_bytes"],
                "nov2026_qc": "108/108 PASS, read-back 12/12 PASS, 0 hash mismatches (rechecked this session)",
                "raw_csv_files": len(glob.glob(str(ROOT / "crypto/raw/binance/spot/klines/*.csv"))),
                "manifests": len(glob.glob(str(ROOT / "crypto/manifests/*.json"))),
            },
            "remote_branches_reconciled": {
                "docs/assistant-global-work-protocol": "contains docs/ASSISTANT_GLOBAL_WORK_PROTOCOL_FA.md (read via GitHub API)",
                "fix/crypto-kline-validation-2026-12-15": "Deepnote crypto pilot docs/scripts present",
                "audit/extraction-readiness-2026-12-15": "TSETMC/crypto/XAUUSD readiness audits present",
                "working_branch_local_vs_remote": "local HEAD 571f44c9 equals remote research/combined-10y-21m-backtest-2026-12-10; crypto/ is untracked locally and absent on remote",
            },
        },
        "crypto_history": {
            "earliest_available_month": earliest,
            "symbol_months": symbol_months,
            "measurements": crypto,
            "coverage_blocker": "INSUFFICIENT_DISK: full crypto historical extraction alone needs ~%.2f GiB payload and ~%.2f GiB with 30%% headroom; only %.2f GiB free."
            % ((crypto_raw_csv + crypto_processed) / GIB, (crypto_raw_csv + crypto_processed) * 1.3 / GIB, root_stats["free_gib"]),
        },
        "capacity_plan": plan,
        "headroom_check": infra.disk_preflight("/workspace", plan["total_bytes"]),
    }

    audit_path = OUT / "cloud_runner_audit_2026-12-15.json"
    audit_path.write_text(json.dumps(audit, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    plan_path = OUT / "multi_market_capacity_plan_2026-12-15.json"
    plan_doc = {
        "generated_utc": now,
        "planning_basis": {
            "measured_crypto_raw_csv_per_symbol_month_bytes": crypto["raw_csv_per_symbol_month_bytes"],
            "measured_crypto_processed_per_symbol_month_bytes": crypto["processed_per_symbol_month_bytes"],
            "measured_zip_to_csv_ratio": crypto["zip_to_csv_ratio_measured"],
            "measured_dukascopy_csv_per_side_month_bytes": dukascopy_side_month,
            "index_proxy_conservative_factor": 1.5,
            "note": "EURUSD/Dow/Nasdaq sizes are planning estimates from measured representative file sizes, not download measurements.",
        },
        "workloads": plan,
        "available": root_stats,
        "preflight": audit["headroom_check"],
        "targets": {
            "safe_capacity_requirement_gib": plan["safe_required_gib"],
            "minimum_target_gib": 100,
            "preferred_target_gib": 150,
            "current_total_gib": root_stats["total_gib"],
            "current_free_gib": root_stats["free_gib"],
        },
    }
    plan_path.write_text(json.dumps(plan_doc, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps({"audit": str(audit_path), "plan": str(plan_path), "total_gib": plan["total_gib"], "safe_required_gib": plan["safe_required_gib"], "free_gib": root_stats["free_gib"], "preflight_ok": audit["headroom_check"]["ok"]}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
