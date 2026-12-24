#!/usr/bin/env python3
"""Fetch latest CISA KEV catalog summary and save JSON + Markdown."""

from __future__ import annotations

import argparse
import datetime as dt
import json
import urllib.request
from pathlib import Path

KEV_URL = "https://www.cisa.gov/sites/default/files/feeds/known_exploited_vulnerabilities.json"


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--out-dir", required=True)
    parser.add_argument("--recent-days", type=int, default=7)
    args = parser.parse_args()

    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    now = dt.datetime.now(dt.timezone.utc)
    cutoff = (now.date() - dt.timedelta(days=args.recent_days)).isoformat()

    try:
        req = urllib.request.Request(KEV_URL, headers={"User-Agent": "security-scan-workflow/1.0"})
        with urllib.request.urlopen(req, timeout=20) as resp:
            data = json.loads(resp.read().decode("utf-8"))
    except Exception as exc:
        err = {"fetched_at": now.strftime("%Y-%m-%dT%H:%M:%SZ"), "error": str(exc)}
        (out_dir / "cisa_kev_latest.json").write_text(json.dumps(err, indent=2), encoding="utf-8")
        (out_dir / "ADVISORY_SUMMARY.md").write_text(f"# CISA KEV Fetch Failed\n\nError: `{exc}`\n", encoding="utf-8")
        print(f"[WARN] CISA KEV fetch failed: {exc}")
        return 0

    vulns = data.get("vulnerabilities", []) or []
    recent = [v for v in vulns if (v.get("dateAdded") or "") >= cutoff]
    recent.sort(key=lambda x: (x.get("dateAdded", ""), x.get("cveID", "")), reverse=True)

    summary = {
        "fetched_at": now.strftime("%Y-%m-%dT%H:%M:%SZ"),
        "catalogVersion": data.get("catalogVersion"),
        "dateReleased": data.get("dateReleased"),
        "count": data.get("count", len(vulns)),
        "recent_cutoff": cutoff,
        "recent_count": len(recent),
        "recent_items": recent[:50],
    }
    (out_dir / "cisa_kev_latest.json").write_text(
        json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8"
    )

    lines = [
        "# External Advisory Summary (CISA KEV)",
        "",
        f"- **Fetched (UTC)**: `{summary['fetched_at']}`",
        f"- **Catalog Version**: `{summary['catalogVersion']}`",
        f"- **Total KEV Entries**: **{summary['count']}**",
        f"- **Added since `{cutoff}`**: **{summary['recent_count']}**",
        "",
        "| Date Added | Due Date | CVE | Vendor / Product | Name |",
        "| --- | --- | --- | --- | --- |",
    ]
    for v in recent[:30]:
        lines.append(
            f"| {v.get('dateAdded', '')} | {v.get('dueDate', '')} | `{v.get('cveID', '')}` | "
            f"{v.get('vendorProject', '')} / {v.get('product', '')} | {str(v.get('vulnerabilityName', ''))[:60]} |"
        )
    if not recent:
        lines.append("| - | - | - | - | No new entries in window |")
    (out_dir / "ADVISORY_SUMMARY.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"[OK] CISA KEV fetched: version={summary['catalogVersion']} count={summary['count']} recent={len(recent)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
