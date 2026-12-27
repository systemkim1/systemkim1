#!/usr/bin/env bash
set -euo pipefail

if ! gh extension list | grep -q 'gh-actions-lock'; then
  gh extension install github/gh-actions-lock
fi
gh actions-lock --no-narrow
gh actions-lock --verify-local
lock=.github/workflows/actions.lock
test -s "$lock"
git diff --exit-code HEAD -- '.github/workflows/*.yml' '.github/workflows/*.yaml'
mkdir -p "$LOCKFILE_DIR"
install -m 0644 "$lock" "$LOCKFILE_DIR/actions.lock"
echo "[OK] Verified actions.lock and prepared the upload copy."
