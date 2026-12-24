#!/usr/bin/env python3
"""Scan and migrate all workflow YAML files in .github/workflows/ with backups."""

from __future__ import annotations

import argparse
import datetime as dt
import json
import re
import shutil
from pathlib import Path

RULES: list[tuple[str, str, str]] = [
    (r"actions/checkout@v[1-6]\b", "actions/checkout@v7", "Upgrade checkout action to v7"),
    (r"actions/setup-python@v[1-6]\b", "actions/setup-python@v7", "Upgrade setup-python action to v7"),
    (r"aquasecurity/setup-trivy@v0\.2\.\d+", "aquasecurity/setup-trivy@v0.3.1", "Fix missing/old setup-trivy tag to v0.3.1"),
    (r"github/codeql-action/upload-sarif@v[1-3]\b", "github/codeql-action/upload-sarif@v4", "Upgrade upload-sarif action to v4"),
    (r"actions/upload-artifact@v[1-6]\b", "actions/upload-artifact@v7", "Upgrade upload-artifact action to v7"),
]

DEPRECATED_PATTERNS: list[tuple[str, str]] = [
    (r"synopsys-sig/intelligent-security-scan@[0-9a-fA-F]+", "Deprecated 2021 Synopsys action (HTTP 409 Azure Blob). Replace with security-scan.yml suite."),
    (r"\{\{PROJECT_NAME\}\}|\{\{PROJECT_VERSION\}\}", "Unreplaced template placeholder detected ({{PROJECT_NAME}} / {{PROJECT_VERSION}})."),
]


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--workflows-dir", default=".github/workflows")
    parser.add_argument("--out-dir", default="security-reports/migrations")
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()

    wf_dir = Path(args.workflows_dir)
    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    ts = dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%d_%H%M%S")
    backup_dir = out_dir / "backups" / ts

    files = sorted([p for p in wf_dir.iterdir() if p.is_file() and p.suffix in (".yml", ".yaml")]) if wf_dir.is_dir() else []
    records: list[dict] = []

    for path in files:
        original = path.read_text(encoding="utf-8", errors="replace")
        updated = original
        changes: list[dict] = []
        warnings: list[str] = []

        for pattern, replacement, reason in RULES:
            matches = re.findall(pattern, updated)
            if matches:
                updated = re.sub(pattern, replacement, updated)
                changes.append({"from": sorted(set(matches)), "to": replacement, "reason": reason})

        for pattern, note in DEPRECATED_PATTERNS:
            if re.search(pattern, updated):
                warnings.append(note)

        modified = updated != original
        if modified and not args.dry_run:
            backup_dir.mkdir(parents=True, exist_ok=True)
            shutil.copy2(path, backup_dir / path.name)
            path.write_text(updated, encoding="utf-8")

        records.append({
            "file": str(path),
            "modified": modified,
            "dry_run": args.dry_run,
            "changes": changes,
            "warnings": warnings,
        })

    payload = {
        "generated_at": dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "workflows_scanned": len(files),
        "workflows_modified": sum(1 for r in records if r["modified"]),
        "workflows_with_warnings": sum(1 for r in records if r["warnings"]),
        "backup_dir": str(backup_dir) if any(r["modified"] for r in records) and not args.dry_run else None,
        "records": records,
    }
    (out_dir / "migration-report.json").write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")

    lines = [
        "# Workflow Batch Migration Report",
        "",
        f"- **Generated (UTC)**: `{payload['generated_at']}`",
        f"- **Scanned**: **{payload['workflows_scanned']}** | **Modified**: **{payload['workflows_modified']}** | **Warnings**: **{payload['workflows_with_warnings']}**",
        f"- **Backup Dir**: `{payload['backup_dir'] or 'none'}`",
        "",
        "| File | Status | Changes | Warnings |",
        "| --- | --- | ---: | ---: |",
    ]
    for r in records:
        status = "MODIFIED" if r["modified"] else ("WARN" if r["warnings"] else "OK")
        lines.append(f"| `{r['file']}` | {status} | {len(r['changes'])} | {len(r['warnings'])} |")
    for r in records:
        if r["changes"] or r["warnings"]:
            lines.extend(["", f"### `{r['file']}`"])
            for c in r["changes"]:
                lines.append(f"- Updated `{', '.join(c['from'])}` → `{c['to']}` ({c['reason']})")
            for w in r["warnings"]:
                lines.append(f"- **Warning**: {w}")

    (out_dir / "MIGRATION_REPORT.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"[OK] Workflow migration scan complete: {len(files)} files, {payload['workflows_modified']} modified, {payload['workflows_with_warnings']} warnings")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
