#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
Plan B: Audit + GitHub publisher
- Audits the existing LiteFinance Plan B outputs.
- Excludes no data and modifies no source files.
- Publishes JSON evidence and audit report to a NEW GitHub branch.
- Does NOT upload parquet/raw data.
- Does NOT modify or merge into main.
"""

from __future__ import annotations

import hashlib
import json
import re
import shutil
import subprocess
import sys
import tempfile
from datetime import datetime, timezone
from pathlib import Path


REPO = "saeid751/xauusd-research-backtest"
BASE_BRANCH = "research/path-b-clean-archive-20261227"

EXPECTED_M1_ROWS = 3_911_943
EXPECTED_M15_ROWS = 261_994

REQUIRED_FILES = [
    Path("input_scope_audit.json"),
    Path("motif_discovery/data_prep_meta.json"),
    Path("motif_discovery/motif_library.json"),
    Path("motif_discovery/data/m1_2016_2026.parquet"),
    Path("motif_discovery/data/m15_2016_2026.parquet"),
]


def run(cmd, cwd=None, capture=True):
    p = subprocess.run(
        cmd,
        cwd=cwd,
        text=True,
        stdout=subprocess.PIPE if capture else None,
        stderr=subprocess.PIPE if capture else None,
    )
    if p.returncode:
        raise RuntimeError(
            f"Command failed ({p.returncode}): {' '.join(map(str, cmd))}\n"
            f"{p.stderr or p.stdout or ''}"
        )
    return p.stdout.strip() if capture else ""


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def redact(value):
    """Remove local Windows usernames and temporary staging paths."""
    if isinstance(value, dict):
        return {k: redact(v) for k, v in value.items()}
    if isinstance(value, list):
        return [redact(v) for v in value]
    if isinstance(value, str):
        value = re.sub(
            r"(?i)[A-Z]:\\Users\\[^\\]+",
            "<REDACTED_WINDOWS_USER>",
            value,
        )
        value = re.sub(
            r"(?i)(?:[A-Z]:\\)?[^\"']*TEMP[^\"']*STAGING[^\"']*",
            "<REDACTED_TEMP_STAGING_PATH>",
            value,
        )
    return value


def audit_outputs(out):
    import pandas as pd

    files = {}
    for rel in REQUIRED_FILES:
        p = out / rel
        if not p.is_file():
            raise FileNotFoundError(f"Required output missing: {p}")
        files[str(rel)] = {
            "bytes": p.stat().st_size,
            "sha256": sha256(p),
        }

    scope_path = out / "input_scope_audit.json"
    meta_path = out / "motif_discovery/data_prep_meta.json"
    library_path = out / "motif_discovery/motif_library.json"

    scope = json.loads(scope_path.read_text(encoding="utf-8"))
    meta = json.loads(meta_path.read_text(encoding="utf-8"))
    library = json.loads(library_path.read_text(encoding="utf-8"))

    scope_text = json.dumps(scope, ensure_ascii=False).lower()
    if "2012_03" not in scope_text and "2012-03" not in scope_text:
        raise AssertionError(
            "Scope audit does not explicitly identify excluded month 2012_03."
        )

    if not isinstance(library, dict) or not library:
        raise AssertionError("motif_library.json is empty or invalid.")

    m1_path = out / "motif_discovery/data/m1_2016_2026.parquet"
    m15_path = out / "motif_discovery/data/m15_2016_2026.parquet"

    m1 = pd.read_parquet(m1_path)
    m15 = pd.read_parquet(m15_path)

    expected_m1_cols = {"ts", "o", "h", "l", "c", "sp"}
    expected_m15_cols = {
        "ts", "o", "h", "l", "c", "sp",
        "n", "atr14", "year", "period",
    }

    if not expected_m1_cols.issubset(m1.columns):
        raise AssertionError(f"M1 columns invalid: {list(m1.columns)}")
    if not expected_m15_cols.issubset(m15.columns):
        raise AssertionError(f"M15 columns invalid: {list(m15.columns)}")

    if len(m1) != EXPECTED_M1_ROWS:
        raise AssertionError(
            f"M1 row count mismatch: {len(m1)} != {EXPECTED_M1_ROWS}"
        )
    if len(m15) != EXPECTED_M15_ROWS:
        raise AssertionError(
            f"M15 row count mismatch: {len(m15)} != {EXPECTED_M15_ROWS}"
        )

    m1_nulls = int(m1.isna().sum().sum())
    m15_nulls = {
        col: int(count)
        for col, count in m15.isna().sum().items()
        if count
    }

    if m1_nulls != 0:
        raise AssertionError(f"M1 contains null values: {m1_nulls}")

    if m15_nulls not in ({}, {"atr14": 13}):
        raise AssertionError(f"Unexpected M15 null values: {m15_nulls}")

    m1_duplicates = int(m1.duplicated().sum())
    m15_duplicates = int(m15.duplicated().sum())

    if m1_duplicates or m15_duplicates:
        raise AssertionError(
            f"Duplicate rows found: M1={m1_duplicates}, M15={m15_duplicates}"
        )

    result = {
        "status": "AUDIT_PASS",
        "project": "LiteFinance XAUUSD_l - Plan B",
        "excluded_month": "2012-03",
        "included_monthly_files": 187,
        "m1_rows": len(m1),
        "m15_rows": len(m15),
        "m1_columns": list(m1.columns),
        "m15_columns": list(m15.columns),
        "m1_nulls": m1_nulls,
        "m15_nulls": m15_nulls,
        "m1_duplicate_rows": m1_duplicates,
        "m15_duplicate_rows": m15_duplicates,
        "files": files,
        "motif_library_keys": list(library.keys()),
        "audit_utc": datetime.now(timezone.utc).isoformat(),
    }

    return result, scope, meta, library


def main():
    import argparse

    parser = argparse.ArgumentParser(
        description="Audit Plan B outputs and publish evidence to GitHub."
    )
    parser.add_argument("--root", default=".", help="Local repository root")
    parser.add_argument(
        "--out",
        default="LITEFINANCE_PLAN_B_EXCLUDING_BAD_MONTH",
        help="Plan B output directory",
    )
    args = parser.parse_args()

    root = Path(args.root).resolve()
    out = Path(args.out)
    if not out.is_absolute():
        out = root / out
    out = out.resolve()

    print("STEP 1/6: Checking repository and output paths")
    if not (root / ".git").exists():
        raise RuntimeError(f"Not a Git repository: {root}")
    if not out.is_dir():
        raise FileNotFoundError(f"Plan B output directory not found: {out}")

    remote = run(["git", "remote", "get-url", "origin"], cwd=root)
    if "github.com" not in remote.lower():
        raise RuntimeError(f"Origin is not a GitHub remote: {remote}")

    print("STEP 2/6: Auditing Plan B outputs")
    audit, scope, meta, library = audit_outputs(out)

    print("STEP 3/6: Preparing privacy-safe evidence")
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    branch = f"evidence/plan-b-litefinance-{stamp}"
    report_dir = Path("reports/path_b") / f"litefinance_plan_b_{stamp}"

    evidence = {
        "input_scope_audit.json": redact(scope),
        "data_prep_meta.json": redact(meta),
        "motif_library.json": redact(library),
    }

    audit["source_output_directory"] = "LITEFINANCE_PLAN_B_EXCLUDING_BAD_MONTH"
    audit["github_branch"] = branch
    audit["github_report_directory"] = report_dir.as_posix()

    readme = f"""# LiteFinance Plan B — Audit Evidence

- Audit status: **{audit['status']}**
- Excluded month: `2012-03`
- Included M1 files: {audit['included_monthly_files']}
- M1 rows: {audit['m1_rows']:,}
- M15 rows: {audit['m15_rows']:,}
- M1 duplicate rows: {audit['m1_duplicate_rows']}
- M15 duplicate rows: {audit['m15_duplicate_rows']}
- M1 null values: {audit['m1_nulls']}
- M15 null values: `{json.dumps(audit['m15_nulls'])}`

Raw source files and parquet datasets are not included in this evidence commit.
Their SHA-256 hashes and sizes are recorded in `audit_report.json`.
"""

    print("STEP 4/6: Fetching approved base branch")
    run(["git", "fetch", "origin", BASE_BRANCH], cwd=root)

    base_sha = run(
        ["git", "rev-parse", f"origin/{BASE_BRANCH}"],
        cwd=root,
    )

    temp_parent = Path(tempfile.mkdtemp(prefix="planb_publish_"))
    worktree = temp_parent / "repo"

    try:
        print("STEP 5/6: Creating isolated evidence branch")
        run(
            ["git", "worktree", "add", "--detach", str(worktree), base_sha],
            cwd=root,
        )
        run(
            ["git", "switch", "-c", branch],
            cwd=worktree,
        )

        dest = worktree / report_dir
        dest.mkdir(parents=True, exist_ok=False)

        for filename, data in evidence.items():
            (dest / filename).write_text(
                json.dumps(data, ensure_ascii=False, indent=2) + "\n",
                encoding="utf-8",
            )

        (dest / "audit_report.json").write_text(
            json.dumps(audit, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
        )
        (dest / "README.md").write_text(readme, encoding="utf-8")

        sums = []
        for rel, info in audit["files"].items():
            sums.append(f"{info['sha256']}  {rel}  ({info['bytes']} bytes)")
        (dest / "SHA256SUMS.txt").write_text(
            "\n".join(sums) + "\n",
            encoding="utf-8",
        )

        # Include this single publisher script for reproducibility.
        script_source = Path(__file__).resolve()
        script_dest = worktree / "scripts/path_b/publish_plan_b.py"
        script_dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(script_source, script_dest)

        paths_to_add = [
            report_dir.as_posix(),
            "scripts/path_b/publish_plan_b.py",
        ]
        run(["git", "add", "--"] + paths_to_add, cwd=worktree)

        staged = run(
            ["git", "diff", "--cached", "--name-only"],
            cwd=worktree,
        )
        if not staged.strip():
            raise RuntimeError("Nothing was staged; refusing empty publication.")

        # Guard: never publish raw or parquet datasets.
        forbidden = (".parquet", ".csv", ".sqlite", ".db", ".tar", ".gz")
        if any(Path(p).suffix.lower() in forbidden for p in staged.splitlines()):
            raise RuntimeError("Safety check failed: raw/data file staged.")

        run(
            [
                "git", "commit", "-m",
                f"Add audited LiteFinance Plan B evidence {stamp}",
            ],
            cwd=worktree,
        )

        local_commit = run(
            ["git", "rev-parse", "HEAD"],
            cwd=worktree,
        )

        print("STEP 6/6: Pushing and independently verifying GitHub read-back")
        run(
            ["git", "push", "-u", "origin", branch],
            cwd=worktree,
        )

        remote_line = run(
            ["git", "ls-remote", "origin", f"refs/heads/{branch}"],
            cwd=worktree,
        )
        if not remote_line:
            raise RuntimeError("GitHub read-back failed: branch not found.")

        remote_sha = remote_line.split()[0]
        if remote_sha != local_commit:
            raise RuntimeError(
                f"Commit mismatch: local={local_commit}, remote={remote_sha}"
            )

        # Verify the report is actually present in the remote branch.
        run(["git", "fetch", "origin", branch], cwd=worktree)
        remote_report = f"origin/{branch}:{report_dir.as_posix()}/audit_report.json"
        run(["git", "cat-file", "-e", remote_report], cwd=worktree)

        print("\nPUBLISH_VERIFIED")
        print(f"Branch: {branch}")
        print(f"Commit: {remote_sha}")
        print(f"Report: https://github.com/{REPO}/tree/{branch}/{report_dir}")
        print(f"Audit: {audit['status']}")
        print("Raw data: NOT uploaded")
        print("main: NOT modified")
        print("Merge: NOT performed")

    finally:
        # Remove only this temporary Git worktree; source/output data are untouched.
        if worktree.exists():
            subprocess.run(
                ["git", "worktree", "remove", "--force", str(worktree)],
                cwd=root,
                text=True,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
            )
        shutil.rmtree(temp_parent, ignore_errors=True)


if __name__ == "__main__":
    try:
        main()
    except Exception as exc:
        print(f"\nPUBLISH_FAILED: {type(exc).__name__}: {exc}")
        sys.exit(1)
