#!/usr/bin/env python3
"""Inspect all feature outputs and write structured per-feature error diagnostics."""

from __future__ import annotations

import argparse
import datetime as dt
import json
from pathlib import Path


def check_json(path: Path, feature: str, guide: str) -> dict:
    if not path.is_file():
        return {"feature": feature, "file": str(path), "status": "MISSING", "detail": "File was not created.", "guide": guide}
    if path.stat().st_size == 0:
        return {"feature": feature, "file": str(path), "status": "EMPTY", "detail": "File is 0 bytes.", "guide": guide}
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except Exception as exc:
        return {"feature": feature, "file": str(path), "status": "INVALID_JSON", "detail": str(exc), "guide": guide}
    if isinstance(data, dict) and data.get("error"):
        return {"feature": feature, "file": str(path), "status": "ERROR", "detail": str(data.get("error")), "guide": guide}
    return {"feature": feature, "file": str(path), "status": "OK", "detail": f"{path.stat().st_size} bytes", "guide": ""}


def check_exists(path: Path, feature: str, guide: str) -> dict:
    if not path.is_file() or path.stat().st_size == 0:
        return {"feature": feature, "file": str(path), "status": "MISSING", "detail": "Missing or empty.", "guide": guide}
    return {"feature": feature, "file": str(path), "status": "OK", "detail": f"{path.stat().st_size} bytes", "guide": ""}


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--report-dir", default="security-reports")
    parser.add_argument("--lockfile-dir", default="lockfiles")
    parser.add_argument("--out-dir", default="security-reports/logs")
    args = parser.parse_args()

    rep = Path(args.report_dir)
    lck = Path(args.lockfile_dir)
    out = Path(args.out_dir)
    out.mkdir(parents=True, exist_ok=True)

    checks = [
        check_json(rep / "raw/trivy.json", "Trivy JSON", "Check setup-trivy version (@v0.3.1) and network access."),
        check_json(rep / "sarif/trivy.sarif", "Trivy SARIF", "Check Trivy scan log in GitHub Actions."),
        check_json(rep / "sbom/sbom-cyclonedx.json", "SBOM CycloneDX", "Verify trivy fs --format cyclonedx support."),
        check_json(rep / "sbom/sbom-spdx.json", "SBOM SPDX", "Verify trivy fs --format spdx-json support."),
        check_json(rep / "raw/semgrep.json", "Semgrep JSON", "Check pip install semgrep and rule download network."),
        check_json(rep / "sarif/semgrep.sarif", "Semgrep SARIF", "Verify semgrep --sarif output."),
        check_json(rep / "raw/gitleaks.json", "Gitleaks JSON", "Check gitleaks v8.30.1 tarball download."),
        check_json(rep / "sarif/gitleaks.sarif", "Gitleaks SARIF", "Verify gitleaks --report-format sarif."),
        check_json(rep / "advisories/cisa_kev_latest.json", "CISA KEV", "Check outbound HTTPS to www.cisa.gov."),
        check_json(rep / "summary/all-vulnerabilities.json", "Aggregator JSON", "Check scripts/aggregate_security_reports.py logs."),
        check_json(rep / "summary/diff.json", "Snapshot Diff", "Check scripts/compare_snapshots.py logs."),
        check_json(rep / "summary/policy.json", "Policy Gate", "Check scripts/check_secrets_policy.py logs."),
        check_exists(lck / "requirements.lock.txt", "Python Lockfile", "Check pip freeze step."),
        check_exists(lck / "conda-lock.yml", "Conda Lockfile", "Check generate_lockfiles.sh."),
        check_exists(lck / "checksums.sha256", "SHA-256 Checksums", "Check sha256sum availability."),
        check_json(lck / "manifest.json", "Manifest JSON", "Check generate_lockfiles.sh."),
        check_json(rep / "migrations/migration-report.json", "Workflow Migration", "Check scripts/migrate_workflows.py logs."),
        check_exists(Path(".github/workflows/actions.lock"), "GitHub Actions Lockfile", "Run 'gh extension install github/gh-actions-lock && gh actions-lock' locally once if GITHUB_TOKEN cannot push .github/workflows/."),
    ]

    ok_cnt = sum(1 for c in checks if c["status"] == "OK")
    err_cnt = len(checks) - ok_cnt
    payload = {
        "generated_at": dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "total_checks": len(checks),
        "ok_count": ok_cnt,
        "issue_count": err_cnt,
        "checks": checks,
    }
    (out / "errors.json").write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")

    lines = [
        "# Per-Feature Health & Error Diagnostics",
        "",
        f"- **Generated (UTC)**: `{payload['generated_at']}`",
        f"- **OK**: **{ok_cnt}** / {len(checks)} | **Issues**: **{err_cnt}**",
        "",
        "| Feature | Status | Detail | Guide |",
        "| --- | --- | --- | --- |",
    ]
    for c in checks:
        lines.append(f"| {c['feature']} | `{c['status']}` | {c['detail']} | {c['guide'] or '-'} |")

    (out / "ERROR_REPORT.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"[OK] Error diagnostics written: {ok_cnt}/{len(checks)} OK, {err_cnt} issues")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
