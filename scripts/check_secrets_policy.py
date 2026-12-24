#!/usr/bin/env python3
"""Evaluate security policy thresholds from metadata.json & findings."""

from __future__ import annotations

import argparse
import json
from pathlib import Path


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--summary-dir", required=True)
    parser.add_argument("--max-critical", type=int, default=0)
    parser.add_argument("--max-high", type=int, default=50)
    args = parser.parse_args()

    summary_dir = Path(args.summary_dir)
    data = json.loads((summary_dir / "all-vulnerabilities.json").read_text(encoding="utf-8"))
    meta = data.get("metadata") or {}
    sc = meta.get("severity_counts") or {}
    findings = data.get("findings") or []

    crit = int(sc.get("CRITICAL", 0))
    high = int(sc.get("HIGH", 0))
    secrets = sum(1 for f in findings if f.get("tool") in ("gitleaks", "trivy-secret"))

    checks = [
        {"policy": f"CRITICAL <= {args.max_critical}", "actual": crit, "passed": crit <= args.max_critical},
        {"policy": f"HIGH <= {args.max_high}", "actual": high, "passed": high <= args.max_high},
        {"policy": "Leaked Secrets == 0", "actual": secrets, "passed": secrets == 0},
    ]
    overall = all(c["passed"] for c in checks)

    result = {"overall_passed": overall, "checks": checks}
    (summary_dir / "policy.json").write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")

    lines = [
        "# Security Policy Gate Check",
        "",
        f"- **Overall Status**: **{'PASS' if overall else 'WARN / REVIEW NEEDED'}**",
        "",
        "| Policy | Actual | Status |",
        "| --- | ---: | --- |",
    ]
    for c in checks:
        lines.append(f"| `{c['policy']}` | {c['actual']} | {'PASS' if c['passed'] else 'FAIL'} |")
    (summary_dir / "POLICY_CHECK.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"[OK] Policy check: overall={'PASS' if overall else 'WARN'} (C={crit}, H={high}, Secrets={secrets})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
