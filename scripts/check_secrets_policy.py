#!/usr/bin/env python3
"""Evaluate security policy thresholds from all-vulnerabilities.json."""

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
    sc = (data.get("metadata") or {}).get("severity_counts") or {}
    findings = data.get("findings") or []
    crit, high = int(sc.get("CRITICAL", 0)), int(sc.get("HIGH", 0))
    clean = not any(f.get("tool") in {"gitleaks", "trivy-secret"} for f in findings)
    checks = [
        {"policy": f"CRITICAL <= {args.max_critical}", "actual": crit, "passed": crit <= args.max_critical},
        {"policy": f"HIGH <= {args.max_high}", "actual": high, "passed": high <= args.max_high},
        {"policy": "Leaked Secrets == 0", "actual": "clear" if clean else "detected", "passed": clean},
    ]
    overall = all(c["passed"] for c in checks)
    (summary_dir / "policy.json").write_text(json.dumps({"overall_passed": overall, "checks": checks}, ensure_ascii=False, indent=2), encoding="utf-8")
    lines = ["# Security Policy Gate Check", "", f"- **Overall**: **{'PASS' if overall else 'WARN / REVIEW NEEDED'}**", "", "| Policy | Actual | Status |", "| --- | ---: | --- |"]
    for c in checks:
        lines.append(f"| `{c['policy']}` | {c['actual']} | {'PASS' if c['passed'] else 'FAIL'} |")
    (summary_dir / "POLICY_CHECK.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"[OK] Policy check: {'PASS' if overall else 'WARN'} (C={crit}, H={high})")
    return 0 if clean else 1


if __name__ == "__main__":
    raise SystemExit(main())
