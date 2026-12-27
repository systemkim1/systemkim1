#!/usr/bin/env bash
set -euo pipefail
REPORT_DIR="${REPORT_DIR:-security-reports}"
mkdir -p "$REPORT_DIR"/{raw,sarif,summary,latest,archive,sbom,advisories}
if [ -n "${CONDA_PREFIX:-}" ] && command -v grype >/dev/null && command -v trivy >/dev/null; then
  REPORT_DIR="$REPORT_DIR" python conda/scan_installed.py
fi
if command -v trivy >/dev/null 2>&1; then
  trivy fs --skip-files environment.yml --scanners vuln,secret,misconfig --severity UNKNOWN,LOW,MEDIUM,HIGH,CRITICAL --skip-dirs "$REPORT_DIR" --format json --output "$REPORT_DIR/raw/trivy.json" . || true
  trivy fs --skip-files environment.yml --scanners vuln,secret,misconfig --severity UNKNOWN,LOW,MEDIUM,HIGH,CRITICAL --skip-dirs "$REPORT_DIR" --format sarif --output "$REPORT_DIR/sarif/trivy.sarif" . || true
  trivy fs --skip-dirs "$REPORT_DIR" --format cyclonedx --output "$REPORT_DIR/sbom/sbom-cyclonedx.json" . || true
fi
command -v semgrep >/dev/null 2>&1 && semgrep scan --config auto --json --output "$REPORT_DIR/raw/semgrep.json" --exclude "$REPORT_DIR" . || true
command -v gitleaks >/dev/null 2>&1 && gitleaks detect --source . --no-banner --redact --report-format json --report-path "$REPORT_DIR/raw/gitleaks.json" || true
python3 scripts/aggregate_security_reports.py --report-root "$REPORT_DIR" --raw-dir "$REPORT_DIR/raw" --sarif-dir "$REPORT_DIR/sarif" --summary-dir "$REPORT_DIR/summary" --latest-dir "$REPORT_DIR/latest" --archive-dir "$REPORT_DIR/archive" --repo "local" --sha "HEAD" --ref "local"
python3 scripts/fetch_external_advisories.py --out-dir "$REPORT_DIR/advisories"
python3 scripts/compare_snapshots.py --archive-dir "$REPORT_DIR/archive" --summary-dir "$REPORT_DIR/summary"
python3 scripts/check_secrets_policy.py --summary-dir "$REPORT_DIR/summary"
echo "[DONE] Local scan & reports updated under $REPORT_DIR/"
