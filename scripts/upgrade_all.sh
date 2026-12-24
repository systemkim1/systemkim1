#!/usr/bin/env bash
set -euo pipefail
echo "[1/4] Upgrading Python build tooling..."
python3 -m pip install --upgrade pip setuptools wheel build
echo "[2/4] Updating Conda environment if present..."
if command -v conda >/dev/null 2>&1 && [ -f environment.yml ]; then
  conda env update -f environment.yml --prune || true
fi
echo "[3/4] Refreshing security tools & advisories..."
python3 -m pip install --upgrade semgrep requests PyYAML || true
python3 scripts/fetch_external_advisories.py --out-dir security-reports/advisories || true
echo "[4/4] Rebuilding Python package..."
python3 -m build --no-isolation || true
echo "[DONE] Upgrade complete."
