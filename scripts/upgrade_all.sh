#!/usr/bin/env bash
set -euo pipefail
if [[ "${1:-}" == "--source" ]]; then
  cd "$(dirname "$0")/.."
  if [[ "$(git branch --show-current)" != main || -n "$(git status --porcelain)" ]]; then
    echo "Source update requires a clean main branch." >&2
    exit 1
  fi
  git fetch --no-tags origin refs/heads/main
  git merge-base --is-ancestor HEAD FETCH_HEAD || {
    echo "Local history differs from origin/main. Review manually." >&2
    exit 1
  }
  git merge --ff-only FETCH_HEAD
  git log -1 --oneline
  exit 0
fi
if (( $# )); then echo "Usage: bash scripts/upgrade_all.sh [--source]" >&2; exit 2; fi
echo "[1/4] Upgrading Python build tooling..."
python3 -m pip install --upgrade pip setuptools wheel build
echo "[2/4] Updating Conda environment if present..."
if command -v conda >/dev/null 2>&1 && [ -f environment.yml ]; then
  conda env update -f environment.yml --prune
fi
echo "[3/4] Refreshing security tools & advisories..."
python3 -m pip install -r app/requirements.txt
python3 scripts/fetch_external_advisories.py --out-dir security-reports/advisories
echo "[4/4] Rebuilding Python package..."
python3 -m build --no-isolation
echo "[DONE] Upgrade complete."
