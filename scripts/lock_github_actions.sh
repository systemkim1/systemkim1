#!/usr/bin/env bash
set -euo pipefail

if ! command -v gh >/dev/null 2>&1; then
  echo "[WARN] GitHub CLI (gh) is not installed; skipping gh actions-lock."
  exit 0
fi

if ! gh extension list 2>/dev/null | grep -q 'gh-actions-lock'; then
  echo "[INFO] Installing github/gh-actions-lock extension..."
  gh extension install github/gh-actions-lock || {
    echo "[WARN] Could not install github/gh-actions-lock."
    exit 0
  }
fi

echo "[INFO] Running gh actions-lock to generate/update .github/workflows/actions.lock..."
if gh actions-lock; then
  echo "[OK] .github/workflows/actions.lock updated."
  gh actions-lock --verify-local || true
else
  echo "[WARN] gh actions-lock exited non-zero (check GH_TOKEN auth / permissions)."
fi
