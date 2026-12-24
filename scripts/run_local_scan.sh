#!/usr/bin/env bash
set -euo pipefail

REPORT_DIR="${REPORT_DIR:-security-reports}"
mkdir -p "$REPORT_DIR"/{raw,sarif,summary,latest,archive,sbom,advisories}

if command -v trivy >/dev/null 2>&1; then
  trivy fs --scanners vuln,secret,misconfig --severity UNKNOWN,LOW,MEDIUM,HIGH,CRITICAL --skip-dirs "$REPORT_DIR" --format json --output "$REPORT_DIR/raw/trivy.json" . || true
  trivy fs --scanners vuln,secret,misconfig --severity UNKNOWN,LOW,MEDIUM,HIGH,CRITICAL --skip-dirs "$REPORT_DIR" --format sarif --output "$REPORT_DIR/sarif/trivy.sarif" . || true
  trivy fs --skip-dirs "$REPORT_DIR" --format cyclonedx --output "$REPORT_DIR/sbom/sbom-cyclonedx.json" . || true
else
  echo "[INFO] trivy not installed; skipping local trivy scan."
fi

if command -v semgrep >/dev/null 2>&1; then
  semgrep scan --config auto --json --output "$REPORT_DIR/raw/semgrep.json" --exclude "$REPORT_DIR" . || true
else
  echo "[INFO] semgrep not installed; skipping local semgrep scan."
fi

if command -v gitleaks >/dev/null 2>&1; then
  gitleaks detect --source . --no-banner --redact --report-format json --report-path "$REPORT_DIR/raw/gitleaks.json" || true
else
  echo "[INFO] gitleaks not installed; skipping local gitleaks scan."
fi

python3 scripts/aggregate_security_reports.py \
  --report-root "$REPORT_DIR" \
  --raw-dir "$REPORT_DIR/raw" \
  --sarif-dir "$REPORT_DIR/sarif" \
  --summary-dir "$REPORT_DIR/summary" \
  --latest-dir "$REPORT_DIR/latest" \
  --archive-dir "$REPORT_DIR/archive" \
  --repo "local" --sha "HEAD" --ref "$(git rev-parse --abbrev-ref HEAD 2>/dev/null || echo local)"

python3 scripts/fetch_external_advisories.py --out-dir "$REPORT_DIR/advisories"
python3 scripts/compare_snapshots.py --archive-dir "$REPORT_DIR/archive" --summary-dir "$REPORT_DIR/summary"
python3 scripts/check_secrets_policy.py --summary-dir "$REPORT_DIR/summary"
echo "[DONE] Reports generated under $REPORT_DIR/"
