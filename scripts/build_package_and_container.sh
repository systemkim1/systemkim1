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
  guards=(--read-only --cap-drop=ALL --security-opt=no-new-privileges)
  docker run --rm -i "${guards[@]}" "$IMAGE_NAME" python - <<'PY'
import os, socket, errno
from app.runtime_guard import restrict_server
assert os.getuid() != 0
try:
    import _sqlite3
except ImportError:
    pass
else:
    raise RuntimeError("Unexpected SQLite access")
restrict_server()
with socket.socket() as sock:
    assert sock.connect_ex(("127.0.0.1", 1)) == errno.EPERM
try:
    os.execv("/bin/false", ["false"])
except PermissionError:
    print("Runtime guard verified: SQLite, connect, exec")
PY
  docker run -d "${guards[@]}" --name sd-smoke -p 127.0.0.1:18080:8080 "$IMAGE_NAME"
  sleep 3
  curl -fsS http://127.0.0.1:18080/api/health
  echo ""
  docker rm -f sd-smoke >/dev/null 2>&1 || true
  echo "[OK] Container smoke test PASSED."
else
  echo "::error::Docker is required for the smoke test."
  exit 1
fi
