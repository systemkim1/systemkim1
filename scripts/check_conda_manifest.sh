#!/usr/bin/env bash
# Trivy supports Conda SBOM; verify secrets/config separately from the installed audit.
set -euo pipefail
out="${REPORT_DIR:-security-reports}/raw"
mkdir -p "$out"
stage=$(mktemp -d)
trap 'rm -rf -- "$stage"' EXIT
install -m 0644 environment.yml "$stage/environment.yml"
trivy fs --scanners secret,misconfig --exit-code 1 --format json --output "$stage/results.json" "$stage"
mv "$stage/results.json" "$out/conda-manifest.json"
test -s "$out/conda-manifest.json"
echo "Conda manifest checked separately. Package vulnerabilities use installed Trivy and Grype inventories."
