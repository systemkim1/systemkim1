#!/usr/bin/env python3
"""Compare the two latest archive snapshots to report new & resolved findings."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any


def key_of(f: dict[str, Any]) -> tuple[str, str, str, str, str]:
    return (
        str(f.get("tool", "")),
        str(f.get("id", "")),
        str(f.get("target", "")),
        str(f.get("line", "")),
        str(f.get("package", "")),
    )


def load_findings(snap_dir: Path) -> list[dict[str, Any]]:
    p = snap_dir / "all-vulnerabilities.json"
    if not p.is_file():
        return []
    data = json.loads(p.read_text(encoding="utf-8"))
    return data.get("findings", []) if isinstance(data, dict) else []


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--archive-dir", required=True)
    parser.add_argument("--summary-dir", required=True)
    args = parser.parse_args()

    archive_dir = Path(args.archive_dir)
    summary_dir = Path(args.summary_dir)
    summary_dir.mkdir(parents=True, exist_ok=True)

    snaps = sorted([p for p in archive_dir.iterdir() if p.is_dir() and (p / "all-vulnerabilities.json").is_file()])
    if len(snaps) < 2:
        payload = {"previous": None, "current": snaps[-1].name if snaps else None, "new_count": 0, "resolved_count": 0, "new": [], "resolved": []}
        (summary_dir / "diff.json").write_text(json.dumps(payload, indent=2), encoding="utf-8")
        (summary_dir / "DIFF_REPORT.md").write_text("# Snapshot Diff Report\n\nBaseline run established (need at least 2 snapshots to compare).\n", encoding="utf-8")
        print("[OK] Diff baseline established (only 1 snapshot)")
        return 0

    prev_dir, curr_dir = snaps[-2], snaps[-1]
    prev_map = {key_of(f): f for f in load_findings(prev_dir)}
    curr_map = {key_of(f): f for f in load_findings(curr_dir)}

    new_items = [curr_map[k] for k in sorted(set(curr_map) - set(prev_map))]
    resolved_items = [prev_map[k] for k in sorted(set(prev_map) - set(curr_map))]

    payload = {
        "previous": prev_dir.name,
        "current": curr_dir.name,
        "new_count": len(new_items),
        "resolved_count": len(resolved_items),
        "new": new_items[:100],
        "resolved": resolved_items[:100],
    }
    (summary_dir / "diff.json").write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")

    lines = [
        "# Snapshot Diff Report",
        "",
        f"- **Previous Snapshot**: `{prev_dir.name}`",
        f"- **Current Snapshot**: `{curr_dir.name}`",
        f"- **New Findings**: **{len(new_items)}**",
        f"- **Resolved Findings**: **{len(resolved_items)}**",
        "",
        "## Newly Added (Top 30)",
        "",
    ]
    if new_items:
        lines.extend(["| Severity | Tool | ID | Target |", "| --- | --- | --- | --- |"])
        for f in new_items[:30]:
            lines.append(f"| {f.get('severity')} | {f.get('tool')} | `{f.get('id')}` | `{f.get('target')}` |")
    else:
        lines.append("No new findings.")
    lines.extend(["", "## Resolved (Top 30)", ""])
    if resolved_items:
        lines.extend(["| Severity | Tool | ID | Target |", "| --- | --- | --- | --- |"])
        for f in resolved_items[:30]:
            lines.append(f"| {f.get('severity')} | {f.get('tool')} | `{f.get('id')}` | `{f.get('target')}` |")
    else:
        lines.append("No resolved findings.")

    (summary_dir / "DIFF_REPORT.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"[OK] Diff complete: +{len(new_items)} new, -{len(resolved_items)} resolved")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
