#!/usr/bin/env python3
"""Rebuild only the 26 missing XAUUSD derived Parquet files from stored M1 CSVs.

Raw M1 files are read-only. July 2015 zero-volume/non-flat candles are preserved
as real OHLC with zero volume (never inferred); December 2026 is built as a
partial month with completeness flags retained. Existing derived files are
never overwritten.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import shutil
import sys
import tempfile
from datetime import datetime, timezone
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from scripts.build_xauusd_timeframes_flat import build
ARCHIVE = ROOT / "storage" / "xauusd" / "verified_archive" / "2026-12-15"
MANIFEST_PATH = ARCHIVE / "MANIFEST.json"
README_PATH = ARCHIVE / "README.md"
OHLCV = ["open", "high", "low", "close", "volume"]


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def read_variant(path: Path) -> pd.DataFrame:
    frame = pd.read_csv(path)
    required = {"timestamp", *OHLCV}
    if not required.issubset(frame.columns):
        raise ValueError(f"{path}: missing columns {sorted(required - set(frame.columns))}")
    ts = pd.to_numeric(frame["timestamp"], errors="coerce")
    if ts.isna().any():
        raise ValueError(f"{path}: non-numeric timestamp")
    index = pd.DatetimeIndex(
        pd.to_datetime(ts.astype("int64"), unit="ms", utc=True), name="timestamp"
    )
    if index.has_duplicates or not index.is_monotonic_increasing:
        raise ValueError(f"{path}: timestamps must be sorted and unique")
    numeric = frame[OHLCV].apply(pd.to_numeric, errors="coerce")
    if not numeric.notna().all().all():
        raise ValueError(f"{path}: non-finite OHLCV values")
    numeric.index = index
    return numeric


def choose_source_variant(month: str, side: str, manifest_by_path: dict) -> tuple[Path, dict]:
    base = ARCHIVE / "raw" / "M1" / side
    regular_name = f"XAUUSD_{month}_M1_{side}.csv"
    candidates = [base / regular_name, base / f"XAUUSD_{month}_M1_{side}_PARTIAL.csv"]
    candidates = [p for p in candidates if p.is_file()]
    if not candidates:
        raise FileNotFoundError(f"no stored M1 source for {month} {side}")

    frames = {p: read_variant(p) for p in candidates}
    for i, left_path in enumerate(candidates):
        for right_path in candidates[i + 1:]:
            left, right = frames[left_path], frames[right_path]
            common = left.index.intersection(right.index)
            if not left.loc[common, OHLCV].equals(right.loc[common, OHLCV]):
                raise ValueError(
                    f"conflicting 2026-12 source variants for {side}: "
                    f"{left_path.name} and {right_path.name} disagree on common timestamps"
                )
            left_superset = len(left.index.difference(right.index)) == 0
            right_superset = len(right.index.difference(left.index)) == 0
            if not left_superset and not right_superset:
                raise ValueError(
                    f"non-nested source variants for {side}; refusing to choose automatically"
                )

    chosen = max(candidates, key=lambda p: (len(frames[p]), p.stat().st_size))
    rel = chosen.relative_to(ARCHIVE).as_posix()
    entry = manifest_by_path.get(rel)
    if entry is None:
        raise ValueError(f"source variant missing from MANIFEST: {rel}")
    actual_hash = sha256(chosen)
    if actual_hash != entry["sha256"] or chosen.stat().st_size != entry["size_bytes"]:
        raise ValueError(f"stored source hash/size mismatch: {rel}")
    return chosen, {
        "path": rel,
        "sha256": actual_hash,
        "size_bytes": chosen.stat().st_size,
        "rows": len(frames[chosen]),
        "variants_compared": [
            {"path": p.relative_to(ARCHIVE).as_posix(), "rows": len(frames[p]),
             "size_bytes": p.stat().st_size, "sha256": sha256(p)}
            for p in candidates
        ],
    }


def compare_december_variants(manifest_by_path: dict) -> dict:
    """Select only a hash-verified December BID/ASK pair with identical indexes."""
    sides, frames, paths = {}, {}, {}
    for side in ("BID", "ASK"):
        base = ARCHIVE / "raw" / "M1" / side
        for variant, suffix in (("REGULAR", ""), ("PARTIAL", "_PARTIAL")):
            path = base / f"XAUUSD_2026-12_M1_{side}{suffix}.csv"
            if not path.is_file():
                continue
            rel = path.relative_to(ARCHIVE).as_posix()
            entry = manifest_by_path.get(rel)
            if entry is None or sha256(path) != entry["sha256"] or path.stat().st_size != entry["size_bytes"]:
                raise ValueError(f"2026-12 variant hash/size mismatch: {rel}")
            frames[(side, variant)] = read_variant(path)
            paths[(side, variant)] = path

        regular, partial = frames.get((side, "REGULAR")), frames.get((side, "PARTIAL"))
        if regular is None or partial is None:
            sides[side] = {"status": "MISSING_VARIANT", "auto_select_allowed": False}
            continue
        common = regular.index.intersection(partial.index)
        mismatch = int(regular.loc[common, OHLCV].ne(partial.loc[common, OHLCV]).any(axis=1).sum())
        regular_only = int(len(regular.index.difference(partial.index)))
        partial_only = int(len(partial.index.difference(regular.index)))
        status = (
            "COMMON_TIMESTAMP_OHLCV_CONFLICT" if mismatch else
            "VARIANTS_IDENTICAL" if not regular_only and not partial_only else
            "PARTIAL_SUPERSET" if not regular_only else
            "REGULAR_SUPERSET" if not partial_only else
            "NON_NESTED_VARIANTS"
        )
        sides[side] = {
            "status": status, "regular_rows": int(len(regular)), "partial_rows": int(len(partial)),
            "common_timestamps": int(len(common)), "regular_only_timestamps": regular_only,
            "partial_only_timestamps": partial_only,
            "common_timestamp_rows_with_ohlcv_mismatch": mismatch,
            "auto_select_allowed": mismatch == 0,
            "partial_only_timestamp_values": [x.isoformat() for x in partial.index.difference(regular.index)],
            "files": [
                {"path": paths[(side, v)].relative_to(ARCHIVE).as_posix(),
                 "rows": int(len(frames[(side, v)])), "size_bytes": paths[(side, v)].stat().st_size,
                 "sha256": sha256(paths[(side, v)]),
                 "first_utc": frames[(side, v)].index[0].isoformat(),
                 "last_utc": frames[(side, v)].index[-1].isoformat()}
                for v in ("REGULAR", "PARTIAL")
            ],
        }

    pair_options = []
    preference = {("REGULAR", "REGULAR"): 0, ("PARTIAL", "REGULAR"): 1,
                  ("REGULAR", "PARTIAL"): 2, ("PARTIAL", "PARTIAL"): 3}
    for bv in ("REGULAR", "PARTIAL"):
        for av in ("REGULAR", "PARTIAL"):
            bid, ask = frames.get(("BID", bv)), frames.get(("ASK", av))
            if bid is None or ask is None:
                continue
            bid_only, ask_only = bid.index.difference(ask.index), ask.index.difference(bid.index)
            conflict = (
                bv == "PARTIAL" and sides["BID"].get("common_timestamp_rows_with_ohlcv_mismatch", 0) > 0
            ) or (
                av == "PARTIAL" and sides["ASK"].get("common_timestamp_rows_with_ohlcv_mismatch", 0) > 0
            )
            pair_options.append({
                "bid_variant": bv, "ask_variant": av, "bid_rows": int(len(bid)),
                "ask_rows": int(len(ask)), "paired_rows": int(len(bid.index.intersection(ask.index))),
                "bid_only_timestamps": int(len(bid_only)), "ask_only_timestamps": int(len(ask_only)),
                "timestamp_indexes_match": not len(bid_only) and not len(ask_only),
                "eligible": not len(bid_only) and not len(ask_only) and not conflict,
                "preference_rank": preference[(bv, av)],
            })
    eligible = sorted((x for x in pair_options if x["eligible"]),
                      key=lambda x: (-x["paired_rows"], x["preference_rank"]))
    selected = None
    if eligible:
        chosen = eligible[0]
        bp, ap = paths[("BID", chosen["bid_variant"])], paths[("ASK", chosen["ask_variant"])]
        selected = {
            **chosen, "bid_path": bp.relative_to(ARCHIVE).as_posix(),
            "ask_path": ap.relative_to(ARCHIVE).as_posix(), "bid_ask_index_match": True,
            "selection_reason": "Largest exact-aligned pair; canonical REGULAR/REGULAR wins equal-row ties.",
            "unmatched_partial_timestamps": {
                side: sides.get(side, {}).get("partial_only_timestamp_values", [])
                for side in ("BID", "ASK")
            },
        }
    return {
        "report_type": "XAUUSD 2026-12 M1 source variant and BID/ASK pair comparison",
        "month": "2026-12", "sides": sides, "pair_options": pair_options,
        "selected_pair": selected, "safe_to_build_december_derived": selected is not None,
        "policy": "Only exact timestamp-aligned BID/ASK pairs are used. Unmatched one-sided quotes remain unchanged in raw files and are excluded from paired derived candles.",
    }


def choose_december_source_pair(manifest_by_path: dict, comparison: dict) -> tuple[Path, Path, dict]:
    selected = comparison.get("selected_pair")
    if not comparison.get("safe_to_build_december_derived") or not selected:
        raise ValueError("no exact timestamp-aligned December BID/ASK source pair is available")
    bid_path, ask_path = ARCHIVE / selected["bid_path"], ARCHIVE / selected["ask_path"]
    info = {}
    for side, path in (("BID", bid_path), ("ASK", ask_path)):
        rel, entry = path.relative_to(ARCHIVE).as_posix(), manifest_by_path.get(path.relative_to(ARCHIVE).as_posix())
        if not path.is_file() or entry is None or sha256(path) != entry["sha256"] or path.stat().st_size != entry["size_bytes"]:
            raise ValueError(f"selected December source hash/size mismatch: {rel}")
        info[side] = {"path": rel, "sha256": sha256(path), "size_bytes": path.stat().st_size,
                      "rows": int(len(read_variant(path)))}
    if not read_variant(bid_path).index.equals(read_variant(ask_path).index):
        raise ValueError("selected December BID/ASK timestamp indexes differ")
    info["selection"] = selected
    return bid_path, ask_path, info


def validate_parquet(path: Path) -> dict:
    frame = pd.read_parquet(path)
    required = {"open", "high", "low", "close", "volume",
                "source_m1_count", "expected_m1_count", "is_complete"}
    missing = required - set(frame.columns)
    if missing:
        raise ValueError(f"{path.name}: missing columns {sorted(missing)}")
    if frame.index.has_duplicates or not frame.index.is_monotonic_increasing:
        raise ValueError(f"{path.name}: index is not sorted and unique")
    source = pd.to_numeric(frame["source_m1_count"], errors="raise")
    expected = pd.to_numeric(frame["expected_m1_count"], errors="raise")
    if (source < 0).any() or (expected < 0).any() or (source > expected).any():
        raise ValueError(f"{path.name}: invalid source/expected minute counts")
    complete = frame["is_complete"].astype(bool)
    if complete.any():
        complete_ohlc = frame.loc[complete, ["open", "high", "low", "close"]]
        if complete_ohlc.isna().any().any():
            raise ValueError(f"{path.name}: complete bars contain null OHLC")
        if not (source.loc[complete].to_numpy() == expected.loc[complete].to_numpy()).all():
            raise ValueError(f"{path.name}: complete flag contradicts source counts")
        if not (
            (complete_ohlc["high"] >= complete_ohlc[["open", "close"]].max(axis=1)).all()
            and (complete_ohlc["low"] <= complete_ohlc[["open", "close"]].min(axis=1)).all()
        ):
            raise ValueError(f"{path.name}: invalid OHLC geometry")
    return {
        "rows": int(len(frame)),
        "complete_bars": int(complete.sum()),
        "incomplete_bars": int((~complete).sum()),
        "first_bar_utc": frame.index[0].isoformat() if len(frame) else None,
        "last_bar_utc": frame.index[-1].isoformat() if len(frame) else None,
    }


def add_manifest_entry(manifest: dict, entry: dict, allow_report_update: bool = False) -> bool:
    existing = {item["path"]: item for item in manifest["files"]}
    rel = entry["path"]
    if rel in existing:
        if existing[rel]["sha256"] != entry["sha256"]:
            if not allow_report_update:
                raise ValueError(f"manifest hash conflict for {rel}")
            existing[rel].update(entry)
        return False
    manifest["files"].append(entry)
    return True


def update_readme(manifest: dict, remaining_missing: list[dict]) -> None:
    qa = manifest["qa"]
    readme = README_PATH.read_text(encoding="utf-8")
    readme = readme.replace(
        "This folder is a byte-exact copy of the audited XAUUSD archive. Only the folder\\nplacement is new. No file was renamed, edited or re-created.",
        "The original raw M1 CSVs and monthly bundles remain byte-exact copies of the\\naudited source archive. The derived Parquet layer was extended by a separate,\\nnon-destructive rebuild on 2026-12-16; no raw source file was overwritten."
    )
    readme = readme.replace("Derived parquet: 3950 files for", f"Derived parquet: {qa['derived_present']} files for")
    timeframe_order = ("D1", "H1", "H4", "M15", "M5", "MN1", "W1")
    timeframe_counts = {
        tf: sum(1 for item in manifest["files"]
                if item.get("kind") == f"derived_{tf.lower()}_parquet")
        for tf in timeframe_order
    }
    timeframe_text = "Files per timeframe: " + json.dumps(timeframe_counts, separators=(", ", ": "))
    readme, timeframe_replacements = re.subn(
        r"Files per timeframe: \\{[^\\n]*\\}",
        lambda _match: timeframe_text,
        readme,
        count=1,
    )
    if timeframe_replacements != 1:
        raise ValueError("README per-timeframe count line not found")

    if remaining_missing:
        missing_text = (
            "12 derived files for 2015-07 were rebuilt. Fourteen 2026-12 derived files remain absent. "
            "No exact timestamp-aligned BID/ASK source pair was available. The 2026-12 "
            "derived layer remains blocked; all raw variants are preserved unchanged."
        )
    else:
        missing_text = (
            "All 3976 expected derived Parquet files are now present. The 12 files for "
            "2015-07 preserve the 17 zero-volume non-flat source rows per side as real "
            "OHLC with zero volume. The 14 files for 2026-12 were built from the canonical "
            "timestamp-aligned BID/ASK pair as a partial period with completeness flags retained. "
            "Five ASK-only timestamps in the supplemental PARTIAL file remain preserved in raw "
            "storage but are excluded from paired derived bars because no BID counterpart exists. "
            "No raw M1 source file was overwritten."
        )
    if missing_text not in readme:
        readme, replacements = re.subn(
            r"26 expected derived parquet files do not\\s+exist:[\\s\\S]*?No empty file was created for any of them\\.",
            missing_text,
            readme,
            count=1,
        )
        if replacements != 1:
            raise ValueError("README missing-derived section could not be replaced")
    README_PATH.write_text(readme, encoding="utf-8")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--archive-dir", type=Path, default=ARCHIVE)
    args = parser.parse_args()
    archive = args.archive_dir.resolve()
    if archive != ARCHIVE.resolve():
        raise ValueError("repair is restricted to the canonical 2026-12-15 archive path")

    manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
    manifest_by_path = {item["path"]: item for item in manifest["files"]}
    missing_items = list(manifest.get("expected_missing", []))
    if not missing_items:
        report_path = ARCHIVE / "reports" / "xauusd_missing_derived_rebuild_2026-12-16.json"
        if report_path.is_file():
            existing_report = json.loads(report_path.read_text(encoding="utf-8"))
            if existing_report.get("status") != "PASS_ALL_DERIVED" or existing_report.get("derived_missing_after") != 0:
                raise ValueError("existing derived rebuild report is not a complete PASS")
            verified = 0
            for item in existing_report.get("outputs", []):
                target = ARCHIVE / item["path"]
                if not target.is_file() or target.stat().st_size != item["size_bytes"] or sha256(target) != item["sha256"]:
                    raise IOError(f"existing repaired output failed read-back verification: {item['path']}")
                validate_parquet(target)
                verified += 1
            if verified != 26:
                raise ValueError(f"expected 26 existing repaired outputs, verified {verified}")
            update_readme(manifest, [])
            print(json.dumps({
                "status": "ALREADY_COMPLETE",
                "derived_present": manifest["qa"]["derived_present"],
                "verified_repaired_outputs": verified,
                "readme_updated": True,
                "raw_m1_modified": False,
            }))
            return 0
        print(json.dumps({"status": "ALREADY_COMPLETE", "derived_present": manifest["qa"]["derived_present"]}))
        return 0
    expected = {(x["month"], x["timeframe"], x["side"], x["expected_filename"]) for x in missing_items}
    allowed_months = {"2015-07", "2026-12"}
    if any(x[0] not in allowed_months for x in expected):
        raise ValueError("unexpected missing month in derived repair manifest")
    july_items = [x for x in missing_items if x["month"] == "2015-07"]
    december_items = [x for x in missing_items if x["month"] == "2026-12"]
    if len(july_items) != 12 or len(december_items) != 14:
        raise ValueError(
            f"expected 12 July and 14 December outputs, got {len(july_items)} and {len(december_items)}"
        )

    december_variant_comparison = compare_december_variants(manifest_by_path)
    december_safe = bool(december_variant_comparison["safe_to_build_december_derived"])
    source_months = ["2015-07", "2015-08"]
    source_info = {}
    build_results = {}
    added_entries = []

    with tempfile.TemporaryDirectory(prefix="xauusd-derived-repair-") as tmp:
        tmp_root = Path(tmp)
        stage = tmp_root / "source"
        stage.mkdir()
        for month in ("2015-07", "2015-08"):
            for side in ("BID", "ASK"):
                chosen, info = choose_source_variant(month, side, manifest_by_path)
                staged_name = f"XAUUSD_{month}_M1_{side}.csv"
                shutil.copyfile(chosen, stage / staged_name)
                source_info[f"{month}:{side}"] = info

        jobs = [("2015-07", "2015-09", tmp_root / "out_2015")]
        if december_safe:
            chosen_bid, chosen_ask, pair_info = choose_december_source_pair(manifest_by_path, december_variant_comparison)
            for side, chosen in (("BID", chosen_bid), ("ASK", chosen_ask)):
                source_info[f"2026-12:{side}"] = pair_info[side]
                staged_name = f"XAUUSD_2026-12_M1_{side}.csv"
                shutil.copyfile(chosen, stage / staged_name)
                chosen_nov = ARCHIVE / "raw" / "M1" / side / f"XAUUSD_2026-11_M1_{side}.csv"
                rel_nov = chosen_nov.relative_to(ARCHIVE).as_posix()
                entry_nov = manifest_by_path.get(rel_nov)
                if not chosen_nov.is_file() or entry_nov is None:
                    raise FileNotFoundError(f"missing November M1 source needed for W1: {rel_nov}")
                if sha256(chosen_nov) != entry_nov["sha256"]:
                    raise ValueError(f"November source hash mismatch: {rel_nov}")
                shutil.copyfile(chosen_nov, stage / chosen_nov.name)
                source_info[f"2026-11:{side}"] = {
                    "path": rel_nov, "sha256": sha256(chosen_nov),
                    "size_bytes": chosen_nov.stat().st_size,
                    "rows": len(read_variant(chosen_nov)),
                }
            source_months.extend(["2026-11", "2026-12"])
            jobs.append(("2026-11", "2027-01", tmp_root / "out_2026"))

        for start_month, end_month, out_dir in jobs:
            result = build(
                stage, start_month, end_month, out_dir,
                overwrite=False, source_commit=None,
                allow_zero_volume_nonflat=True,
            )
            if result.get("errors") or result.get("missing_source_files"):
                raise RuntimeError(
                    f"derived build failed for {start_month}: "
                    f"errors={result.get('errors')} missing={result.get('missing_source_files')}"
                )
            # The builder emits six non-weekly timeframes per month and side,
            # plus stitched W1 partitions across month boundaries. Its verified
            # output manifest for this two-month range contains 30 outputs.
            if result.get("output_file_count") != 30:
                raise RuntimeError(
                    f"expected 30 build outputs for {start_month}, got {result.get('output_file_count')}"
                )
            build_results[start_month] = result
            if start_month == "2015-07":
                july_month = next(x for x in result["months"] if x["month"] == "2015-07")
                for side in ("BID", "ASK"):
                    observed_artifacts = int(july_month["sides"][side]["zero_volume_nonflat_rows"])
                    if observed_artifacts != 17:
                        raise ValueError(
                            f"expected 17 zero-volume non-flat rows for 2015-07 {side}; found {observed_artifacts}"
                        )
            build_manifest_path = (
                ARCHIVE / "reports" /
                f"xauusd_timeframe_build_manifest_{start_month}_{end_month}_2026-12-16.json"
            )
            build_manifest_path.parent.mkdir(parents=True, exist_ok=True)
            build_manifest_path.write_text(
                json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
            )

        output_details = []
        output_items = july_items + (december_items if december_safe else [])
        for item in output_items:
            month = item["month"]
            timeframe = item["timeframe"]
            side = item["side"]
            filename = item["expected_filename"]
            out_dir = tmp_root / ("out_2015" if month == "2015-07" else "out_2026")
            built = out_dir / filename
            if not built.is_file():
                raise FileNotFoundError(f"builder did not create expected output {filename}")
            details = validate_parquet(built)
            target = ARCHIVE / "derived" / timeframe / side / filename
            if target.exists():
                raise FileExistsError(f"refusing to overwrite existing derived output: {target}")
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(built, target)
            if sha256(built) != sha256(target) or built.stat().st_size != target.stat().st_size:
                raise IOError(f"copy/read-back integrity failure for {filename}")
            source_note = source_info[f"{month}:{side}"]["path"]
            notes = [
                f"rebuilt from immutable M1 source; selected source: {source_note}",
                "all bars retain source_m1_count, expected_m1_count and is_complete; incomplete bars must not be used for signals or execution",
            ]
            if month == "2015-07":
                notes.append(
                    "source contains 17 zero-volume non-flat M1 rows for this side; OHLC was preserved and volume was not inferred"
                )
            if month == "2026-12":
                notes.append("2026-12 is a partial month; this file is not a full-month dataset")
            rel = target.relative_to(ARCHIVE).as_posix()
            entry = {
                "path": rel,
                "source_file": source_note,
                "size_bytes": target.stat().st_size,
                "sha256": sha256(target),
                "kind": f"derived_{timeframe.lower()}_parquet",
                "timeframe": timeframe,
                "side": side,
                "period": month,
                "status": "present",
                "notes": notes,
            }
            if add_manifest_entry(manifest, entry):
                added_entries.append(rel)
            output_details.append({
                "path": rel, "sha256": entry["sha256"], "size_bytes": entry["size_bytes"],
                **details, "source_file": source_note,
            })

    remaining_missing = december_items if not december_safe else []
    qa = manifest["qa"]
    qa["derived_present"] = int(qa["derived_expected"]) - len(remaining_missing)
    qa["derived_missing"] = len(remaining_missing)
    qa["derived_rebuild"] = {
        "generated_utc": datetime.now(timezone.utc).isoformat(),
        "status": "PASS_ALL_DERIVED" if not remaining_missing else "PASS_JULY_ONLY_DECEMBER_VARIANTS_CONFLICT",
        "file_count": len(output_details),
        "months_built": ["2015-07"] + (["2026-12"] if december_safe else []),
        "source_months_used": list(source_months),
        "zero_volume_nonflat_policy": "preserve OHLC; do not infer volume; record 17 rows per side for 2015-07",
        "partial_month_policy": "2026-12 outputs are built only after source variants are proven consistent; incomplete bars remain ineligible",
        "december_source_variant_review": december_variant_comparison,
        "raw_m1_modified": False,
    }
    manifest["expected_missing"] = remaining_missing

    report = {
        "report_type": "XAUUSD missing derived Parquet rebuild",
        "generated_utc": qa["derived_rebuild"]["generated_utc"],
        "status": qa["derived_rebuild"]["status"],
        "raw_m1_modified": False,
        "derived_expected": int(qa["derived_expected"]),
        "derived_present_after": int(qa["derived_present"]),
        "derived_missing_after": int(qa["derived_missing"]),
        "remaining_missing_derived_files": [
            {"month": x["month"], "timeframe": x["timeframe"], "side": x["side"],
             "filename": x["expected_filename"]} for x in remaining_missing
        ],
        "december_source_variant_comparison": december_variant_comparison,
        "builds": {
            start: {
                "status": result["status"],
                "archive_certified": result["archive_certified"],
                "source_file_count": result["source_file_count"],
                "output_file_count": result["output_file_count"],
                "unclassified_expected_open_m1_gap_minutes_total":
                    result["unclassified_expected_open_m1_gap_minutes_total"],
                "errors": result["errors"],
            }
            for start, result in build_results.items()
        },
        "source_files": source_info,
        "outputs": output_details,
        "remaining_archive_limitations": {
            "unresolved_expected_open_gaps": qa["gaps_unresolved_no_evidence"],
            "unresolved_missing_minutes_both_sides": qa["missing_minutes_unresolved"],
            "archive_temporal_verdict": qa["verdict_temporal_completeness"],
            "archive_overall_verdict": qa["verdict_overall"],
            "2026-12_derived_missing": len(remaining_missing),
            "2026-12_reason": "no hash-verified timestamp-aligned BID/ASK source pair was available; all raw variants remain unchanged" if remaining_missing else None,
        },
    }
    report_rel = "reports/xauusd_missing_derived_rebuild_2026-12-16.json"
    report_path = ARCHIVE / report_rel
    report_path.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    if add_manifest_entry(manifest, {
        "path": report_rel, "source_file": report_rel,
        "size_bytes": report_path.stat().st_size, "sha256": sha256(report_path),
        "kind": "audit_artifact", "timeframe": "n/a", "side": "n/a",
        "period": "derived_rebuild_2026-12-16", "status": "present",
        "notes": ["derived-only repair; original M1 sources unchanged"],
    }, allow_report_update=True):
        added_entries.append(report_rel)

    for start_month, end_month in (("2015-07", "2015-09"), ("2026-11", "2027-01")):
        rel = f"reports/xauusd_timeframe_build_manifest_{start_month}_{end_month}_2026-12-16.json"
        path = ARCHIVE / rel
        if add_manifest_entry(manifest, {
            "path": rel, "source_file": rel, "size_bytes": path.stat().st_size,
            "sha256": sha256(path), "kind": "audit_artifact",
            "timeframe": "n/a", "side": "n/a", "period": "derived_rebuild_2026-12-16",
            "status": "present", "notes": ["build manifest for targeted derived repair"],
        }, allow_report_update=True):
            added_entries.append(rel)

    variant_rel = "reports/xauusd_2026-12_source_variant_comparison_2026-12-16.json"
    variant_path = ARCHIVE / variant_rel
    variant_path.write_text(
        json.dumps(december_variant_comparison, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    if add_manifest_entry(manifest, {
        "path": variant_rel, "source_file": variant_rel,
        "size_bytes": variant_path.stat().st_size, "sha256": sha256(variant_path),
        "kind": "audit_artifact", "timeframe": "n/a", "side": "n/a",
        "period": "source_variant_review_2026-12-16", "status": "present",
        "notes": ["2026-12 BID/ASK source variants compared; no conflicting variant overwritten"],
    }, allow_report_update=True):
        added_entries.append(variant_rel)

    for start_month in build_results:
        end_month = "2015-09" if start_month == "2015-07" else "2027-01"
        rel = f"reports/xauusd_timeframe_build_manifest_{start_month}_{end_month}_2026-12-16.json"
        path = ARCHIVE / rel
        if add_manifest_entry(manifest, {
            "path": rel, "source_file": rel, "size_bytes": path.stat().st_size,
            "sha256": sha256(path), "kind": "audit_artifact",
            "timeframe": "n/a", "side": "n/a", "period": "derived_rebuild_2026-12-16",
            "status": "present", "notes": ["build manifest for targeted July 2015 derived repair"],
        }, allow_report_update=True):
            added_entries.append(rel)

    verification = manifest["verification"]
    verification["placed_payload_files"] = len(manifest["files"])
    verification["report_files"] = sum(1 for x in manifest["files"] if x.get("kind") in ("audit_artifact", "audit_pointer"))
    verification["files_not_covered_by_audit_run"] = sorted(
        set(verification.get("files_not_covered_by_audit_run", [])) | set(added_entries)
    )
    manifest["files"].sort(key=lambda x: x["path"])
    manifest["files"].sort(key=lambda x: x["path"])
    manifest["last_updated_utc"] = report["generated_utc"]
    MANIFEST_PATH.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    update_readme(manifest, remaining_missing)

    print(json.dumps({
        "status": report["status"],
        "outputs": len(output_details),
        "new_manifest_entries": len(added_entries),
        "derived_present": qa["derived_present"],
        "derived_missing": qa["derived_missing"],
        "december_variant_conflict": not december_safe,
        "raw_m1_modified": False,
        "archive_temporal_verdict": qa["verdict_temporal_completeness"],
        "archive_overall_verdict": qa["verdict_overall"],
    }, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
