#!/usr/bin/env python3
"""Aggregate Trivy, Semgrep, and Gitleaks JSON reports into unified outputs."""

from __future__ import annotations

import argparse
import csv
import datetime as dt
import json
import shutil
from collections import Counter
from pathlib import Path
from typing import Any

SEVERITY_ORDER = ["CRITICAL", "HIGH", "MEDIUM", "LOW", "INFO", "UNKNOWN"]


def load_json(path: Path) -> Any | None:
    if not path.is_file() or path.stat().st_size == 0:
        return None
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        print(f"[WARN] Failed to parse {path}: {exc}")
        return None


def norm_severity(raw: str | None) -> str:
    if not raw:
        return "UNKNOWN"
    val = str(raw).strip().upper()
    mapping = {
        "ERROR": "HIGH",
        "WARNING": "MEDIUM",
        "NOTE": "LOW",
        "INFORMATIONAL": "INFO",
    }
    val = mapping.get(val, val)
    return val if val in SEVERITY_ORDER else "UNKNOWN"


def parse_trivy(data: Any) -> list[dict[str, Any]]:
    findings: list[dict[str, Any]] = []
    if not isinstance(data, dict):
        return findings
    for result in data.get("Results", []) or []:
        target = result.get("Target", "")
        for v in result.get("Vulnerabilities", []) or []:
            findings.append(
                {
                    "tool": "trivy-vuln",
                    "id": v.get("VulnerabilityID", ""),
                    "severity": norm_severity(v.get("Severity")),
                    "title": v.get("Title") or v.get("VulnerabilityID", ""),
                    "target": target,
                    "package": v.get("PkgName", ""),
                    "installed_version": v.get("InstalledVersion", ""),
                    "fixed_version": v.get("FixedVersion", ""),
                    "line": "",
                    "url": v.get("PrimaryURL", ""),
                    "description": (v.get("Description") or "").replace("\n", " ")[:400],
                }
            )
        for s in result.get("Secrets", []) or []:
            findings.append(
                {
                    "tool": "trivy-secret",
                    "id": s.get("RuleID", ""),
                    "severity": norm_severity(s.get("Severity")),
                    "title": s.get("Title", "Secret detected"),
                    "target": target,
                    "package": "",
                    "installed_version": "",
                    "fixed_version": "Rotate & remove secret",
                    "line": str(s.get("StartLine", "")),
                    "url": "",
                    "description": s.get("Category", ""),
                }
            )
        for m in result.get("Misconfigurations", []) or []:
            findings.append(
                {
                    "tool": "trivy-misconfig",
                    "id": m.get("ID", ""),
                    "severity": norm_severity(m.get("Severity")),
                    "title": m.get("Title", ""),
                    "target": target,
                    "package": "",
                    "installed_version": "",
                    "fixed_version": m.get("Resolution", ""),
                    "line": str((m.get("CauseMetadata") or {}).get("StartLine", "")),
                    "url": m.get("PrimaryURL", ""),
                    "description": (m.get("Description") or "").replace("\n", " ")[:400],
                }
            )
    return findings


def parse_semgrep(data: Any) -> list[dict[str, Any]]:
    findings: list[dict[str, Any]] = []
    if not isinstance(data, dict):
        return findings
    for r in data.get("results", []) or []:
        extra = r.get("extra") or {}
        meta = extra.get("metadata") or {}
        refs = meta.get("references") or []
        findings.append(
            {
                "tool": "semgrep",
                "id": r.get("check_id", ""),
                "severity": norm_severity(extra.get("severity")),
                "title": (extra.get("message") or "")[:160],
                "target": r.get("path", ""),
                "package": "",
                "installed_version": "",
                "fixed_version": meta.get("fix", "") or "",
                "line": str((r.get("start") or {}).get("line", "")),
                "url": refs[0] if isinstance(refs, list) and refs else "",
                "description": (extra.get("message") or "").replace("\n", " ")[:400],
            }
        )
    return findings


def parse_gitleaks(data: Any) -> list[dict[str, Any]]:
    findings: list[dict[str, Any]] = []
    if not isinstance(data, list):
        return findings
    for g in data:
        findings.append(
            {
                "tool": "gitleaks",
                "id": g.get("RuleID", ""),
                "severity": "HIGH",
                "title": g.get("Description", "Secret leaked"),
                "target": g.get("File", ""),
                "package": "",
                "installed_version": "",
                "fixed_version": "Rotate & revoke credential",
                "line": str(g.get("StartLine", "")),
                "url": "",
                "description": f"commit={str(g.get('Commit', ''))[:12]}",
            }
        )
    return findings


def deduplicate(items: list[dict[str, Any]]) -> list[dict[str, Any]]:
    seen: set[tuple[str, str, str, str, str]] = set()
    unique: list[dict[str, Any]] = []
    for f in items:
        key = (
            f.get("tool", ""),
            f.get("id", ""),
            f.get("target", ""),
            str(f.get("line", "")),
            f.get("package", ""),
        )
        if key in seen:
            continue
        seen.add(key)
        unique.append(f)
    return unique


def sort_key(item: dict[str, Any]) -> tuple[int, str, str, str]:
    sev = item.get("severity", "UNKNOWN")
    idx = SEVERITY_ORDER.index(sev) if sev in SEVERITY_ORDER else len(SEVERITY_ORDER)
    return (idx, item.get("tool", ""), item.get("id", ""), item.get("target", ""))


def render_markdown(title: str, findings: list[dict[str, Any]], meta: dict[str, Any], max_rows: int = 100) -> str:
    sev_counts = Counter(f["severity"] for f in findings)
    tool_counts = Counter(f["tool"] for f in findings)
    lines = [
        f"# {title}",
        "",
        f"- **Repository**: `{meta['repository']}`",
        f"- **Generated (UTC)**: `{meta['generated_at']}`",
        f"- **Branch / Ref**: `{meta['ref']}`",
        f"- **Commit**: `{meta['sha']}`",
        f"- **Workflow Run**: {meta['run_url'] or 'local'}",
        f"- **Total Findings (deduplicated)**: **{len(findings)}**",
        "",
        "## Severity Summary",
        "",
        "| Severity | Count |",
        "| --- | ---: |",
    ]
    for sev in SEVERITY_ORDER:
        lines.append(f"| {sev} | {sev_counts.get(sev, 0)} |")

    lines.extend(["", "## Tool Summary", "", "| Tool | Count |", "| --- | ---: |"])
    if tool_counts:
        for tool, cnt in sorted(tool_counts.items()):
            lines.append(f"| {tool} | {cnt} |")
    else:
        lines.append("| (none) | 0 |")

    lines.extend(["", f"## Findings (Top {max_rows})", ""])
    if findings:
        lines.append("| Severity | Tool | ID | Target | Fix / Action |")
        lines.append("| --- | --- | --- | --- | --- |")
        for f in findings[:max_rows]:
            target_disp = f["target"] + (f":{f['line']}" if f.get("line") else "")
            fix_disp = (f.get("fixed_version") or "").replace("|", "/")[:80]
            lines.append(
                f"| {f['severity']} | {f['tool']} | `{f['id']}` | `{target_disp}` | {fix_disp} |"
            )
        if len(findings) > max_rows:
            lines.append("")
            lines.append(f"> Showing {max_rows} of {len(findings)} findings. See `all-vulnerabilities.csv` or `all-vulnerabilities.json`.")
    else:
        lines.append("No vulnerabilities, secrets, or misconfigurations were reported.")
    return "\n".join(lines) + "\n"


def update_index(report_root: Path, archive_dir: Path) -> None:
    snaps = sorted([p for p in archive_dir.iterdir() if p.is_dir()], reverse=True)
    lines = [
        "# Security Reports Archive Index",
        "",
        "| Timestamp (UTC) | Total | Critical | High | Medium | Low | Report |",
        "| --- | ---: | ---: | ---: | ---: | ---: | --- |",
    ]
    for snap in snaps[:50]:
        meta = load_json(snap / "metadata.json")
        if not isinstance(meta, dict):
            continue
        sc = meta.get("severity_counts") or {}
        lines.append(
            f"| `{snap.name}` | {meta.get('total_findings', 0)} | {sc.get('CRITICAL', 0)} | "
            f"{sc.get('HIGH', 0)} | {sc.get('MEDIUM', 0)} | {sc.get('LOW', 0)} | "
            f"[SECURITY_REPORT.md](archive/{snap.name}/SECURITY_REPORT.md) |"
        )
    (report_root / "INDEX.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


def write_outputs(
    raw_count: int,
    findings: list[dict[str, Any]],
    report_root: Path,
    summary_dir: Path,
    latest_dir: Path,
    archive_dir: Path,
    meta: dict[str, Any],
) -> dict[str, Any]:
    summary_dir.mkdir(parents=True, exist_ok=True)
    latest_dir.mkdir(parents=True, exist_ok=True)
    archive_dir.mkdir(parents=True, exist_ok=True)

    findings.sort(key=sort_key)
    sev_counts = Counter(f["severity"] for f in findings)
    tool_counts = Counter(f["tool"] for f in findings)
    crit_high = [f for f in findings if f["severity"] in ("CRITICAL", "HIGH")]

    full_meta = {
        **meta,
        "raw_findings": raw_count,
        "total_findings": len(findings),
        "duplicates_removed": max(0, raw_count - len(findings)),
        "severity_counts": {k: sev_counts.get(k, 0) for k in SEVERITY_ORDER},
        "tool_counts": dict(sorted(tool_counts.items())),
    }

    json_path = summary_dir / "all-vulnerabilities.json"
    json_path.write_text(
        json.dumps({"metadata": full_meta, "findings": findings}, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )

    meta_path = summary_dir / "metadata.json"
    meta_path.write_text(json.dumps(full_meta, ensure_ascii=False, indent=2), encoding="utf-8")

    crit = sev_counts.get("CRITICAL", 0)
    high = sev_counts.get("HIGH", 0)
    badge_color = "red" if crit > 0 else ("orange" if high > 0 else "brightgreen")
    badge_path = summary_dir / "badge.json"
    badge_path.write_text(
        json.dumps(
            {
                "schemaVersion": 1,
                "label": "security",
                "message": f"C:{crit} H:{high} Total:{len(findings)}",
                "color": badge_color,
            },
            ensure_ascii=False,
            indent=2,
        ),
        encoding="utf-8",
    )

    csv_path = summary_dir / "all-vulnerabilities.csv"
    fieldnames = [
        "tool",
        "severity",
        "id",
        "title",
        "target",
        "line",
        "package",
        "installed_version",
        "fixed_version",
        "url",
        "description",
    ]
    with csv_path.open("w", encoding="utf-8-sig", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=fieldnames)
        writer.writeheader()
        for row in findings:
            writer.writerow({k: row.get(k, "") for k in fieldnames})

    md_path = summary_dir / "SECURITY_REPORT.md"
    md_path.write_text(
        render_markdown(f"Security Scan Report ({meta['repository']})", findings, full_meta, max_rows=100),
        encoding="utf-8",
    )

    ch_path = summary_dir / "CRITICAL_HIGH_ONLY.md"
    ch_path.write_text(
        render_markdown(f"Critical & High Findings ({meta['repository']})", crit_high, full_meta, max_rows=200),
        encoding="utf-8",
    )

    stamp = meta["timestamp_slug"]
    snap_dir = archive_dir / stamp
    snap_dir.mkdir(parents=True, exist_ok=True)
    for src in (json_path, meta_path, badge_path, csv_path, md_path, ch_path):
        shutil.copy2(src, latest_dir / src.name)
        shutil.copy2(src, snap_dir / src.name)

    update_index(report_root, archive_dir)
    return full_meta


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--report-root", default="security-reports")
    parser.add_argument("--raw-dir", required=True)
    parser.add_argument("--sarif-dir", required=True)
    parser.add_argument("--summary-dir", required=True)
    parser.add_argument("--latest-dir", required=True)
    parser.add_argument("--archive-dir", required=True)
    parser.add_argument("--repo", default="local")
    parser.add_argument("--sha", default="HEAD")
    parser.add_argument("--ref", default="main")
    parser.add_argument("--run-url", default="")
    parser.add_argument("--fail-on-critical", action="store_true")
    args = parser.parse_args()

    raw_dir = Path(args.raw_dir)
    combined: list[dict[str, Any]] = []
    combined.extend(parse_trivy(load_json(raw_dir / "trivy.json")))
    combined.extend(parse_semgrep(load_json(raw_dir / "semgrep.json")))
    combined.extend(parse_gitleaks(load_json(raw_dir / "gitleaks.json")))

    raw_count = len(combined)
    deduped = deduplicate(combined)

    now = dt.datetime.now(dt.timezone.utc)
    meta = {
        "generated_at": now.strftime("%Y-%m-%dT%H:%M:%SZ"),
        "timestamp_slug": now.strftime("%Y-%m-%d_%H%M%S"),
        "repository": args.repo,
        "sha": args.sha,
        "ref": args.ref,
        "run_url": args.run_url,
    }

    full_meta = write_outputs(
        raw_count=raw_count,
        findings=deduped,
        report_root=Path(args.report_root),
        summary_dir=Path(args.summary_dir),
        latest_dir=Path(args.latest_dir),
        archive_dir=Path(args.archive_dir),
        meta=meta,
    )
    print(f"[OK] Aggregated {full_meta['total_findings']} unique findings (raw={raw_count}, dup={full_meta['duplicates_removed']})")
    if args.fail_on_critical and full_meta["severity_counts"].get("CRITICAL", 0) > 0:
        print("[FAIL] Critical vulnerabilities detected and fail_on_critical=true")
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
