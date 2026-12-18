#!/usr/bin/env python3
"""Generate the 10-year XAUUSD extraction plan report (120 months).

No network access is required; statuses reflect what is verifiable in this
environment. Live Release metadata requires GitHub API access (blocker B2).
"""
from __future__ import annotations

import json
import sys
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from scripts.plan_xauusd_ten_year import build_plan

OUT = ROOT / "reports" / "execution" / "xauusd_ten_year_plan.json"

# Months with source-QC evidence from the initial audit (2016-12..2017-07).
AUDIT_NOTES = {
    "2016-12": "Bid/Ask each lack 60 expected minutes at 2016-12-25 23:00-23:59 UTC (Sunday opening hour). Source gap; not certified.",
    "2017-01": "Bid/Ask each lack 60 expected minutes at 2017-01-01 23:00-23:59 UTC (Sunday opening hour). Source gap; not certified.",
    "2017-02": "Monthly source QC passed in initial audit; Release publication failed with HTTP 403. Status unverified.",
    "2017-03": "Monthly source QC passed in initial audit; Release publication failed with HTTP 403. Status unverified.",
    "2017-04": "Good Friday bullion closure 2017-04-13 22:00 to 2017-04-14 20:59 UTC. Calendar fix applied.",
    "2017-06": "One missing expected minute at 2017-06-23 20:59 UTC; within QC tolerance; Release publication needed.",
    "2017-07": "One non-flat positive-volume out-of-session bar at 2017-07-04 17:00 UTC; one missing minute at 2017-07-07 20:59 UTC. Unresolved boundary conflict.",
}


def main() -> int:
    plan = build_plan("2016-12-01", "2026-12-01")
    assert len(plan) == 120, len(plan)

    months = []
    for item in plan:
        label = item["label"]
        note = AUDIT_NOTES.get(label)
        months.append({
            "label": label,
            "from_utc": item["from"],
            "to_utc_exclusive": item["to"],
            "release_tag_v2": item["raw_tag_v2"],
            "release_tag_v1": item["raw_tag_v1"],
            "asset_name_pattern": f"xauusd-{label}.tar.gz (v1) or xauusd-{label}-v2.tar.gz (v2)",
            "release_status": "NOT VERIFIED IN THIS ENVIRONMENT (no GitHub API access)",
            "asset_type": "monthly tar.gz (Bid CSV + Ask CSV + manifest.json)",
            "validation_status": "NOT VERIFIED" if note is None else f"PARTIAL EVIDENCE: {note}",
            "approx_size_bytes": None,
            "required_action": (
                "Verify v2 then v1 Release via API; reuse if valid; otherwise extract+QC+publish only with explicit consent."
            ),
            "audit_note": note,
        })

    report = {
        "generated_utc": "2026-12-09",
        "range": {"start": "2016-12-01", "end_exclusive": "2026-12-01", "months": 120},
        "source": "scripts/plan_xauusd_ten_year.py",
        "verification_limits": [
            "No GitHub API access in this environment (blocker B2); Release existence/sizes are NOT verified here.",
            "Release sizes are null; run verifier in CI with --confirm-download to populate.",
            "No extraction or publish performed.",
        ],
        "total_approx_recovery_bytes": None,
        "new_download_bytes_estimate": None,
        "months": months,
        "summary": {
            "total_months": len(months),
            "verified_months": 0,
            "not_verified_months": len(months),
        },
    }

    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"wrote {OUT} ({len(months)} months)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
