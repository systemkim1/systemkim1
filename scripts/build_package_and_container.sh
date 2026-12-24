#!/usr/bin/env bash
set -euo pipefail
IMAGE_NAME="${IMAGE_NAME:-security-dashboard:latest}"
echo "[1/3] Building Python package (.whl / .tar.gz)..."
python3 -m pip install --quiet --upgrade build setuptools wheel
python3 -m build
if command -v docker >/dev/null 2>&1; then
  echo "[2/3] Building Docker image: $IMAGE_NAME"
  docker build -t "$IMAGE_NAME" .
  echo "[3/3] Running container smoke test..."
  docker rm -f sd-smoke >/dev/null 2>&1 || true
  docker run -d --name sd-smoke -p 18080:8080 "$IMAGE_NAME"
  sleep 3
  curl -fsS http://127.0.0.1:18080/api/health
  echo ""
  docker rm -f sd-smoke >/dev/null 2>&1 || true
  echo "[OK] Container smoke test PASSED."
else
  echo "[INFO] Docker not available on this host; skipped image build."
fi
