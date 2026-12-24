#!/usr/bin/env bash
set -euo pipefail

LOCKFILE_DIR="${LOCKFILE_DIR:-lockfiles}"
REPORT_DIR="${REPORT_DIR:-security-reports}"
mkdir -p "$LOCKFILE_DIR"

echo "[1/5] Generating Python requirements.lock.txt & constraints.txt..."
python3 -m pip freeze --all | LC_ALL=C sort > "$LOCKFILE_DIR/requirements.lock.txt"
grep -E '^[A-Za-z0-9_.-]+==' "$LOCKFILE_DIR/requirements.lock.txt" > "$LOCKFILE_DIR/constraints.txt" || cp "$LOCKFILE_DIR/requirements.lock.txt" "$LOCKFILE_DIR/constraints.txt"

echo "[2/5] Generating uv.lock or pinned pyproject lock manifest..."
if command -v uv >/dev/null 2>&1; then
  uv lock --offline >/dev/null 2>&1 || uv lock >/dev/null 2>&1 || true
  if [ -f uv.lock ]; then
    cp uv.lock "$LOCKFILE_DIR/uv.lock"
  fi
fi
if [ ! -f "$LOCKFILE_DIR/uv.lock" ]; then
  {
    echo "version = 1"
    echo "generator = \"security-scan-workflow\""
    echo "python = \"$(python3 -c 'import sys; print(sys.version.split()[0])')\""
    echo ""
    echo "# Pinned packages snapshot"
    awk '{print "\"" $0 "\""}' "$LOCKFILE_DIR/constraints.txt"
  } > "$LOCKFILE_DIR/uv.lock"
fi

echo "[3/5] Generating conda-lock.yml..."
if command -v conda >/dev/null 2>&1; then
  conda list --explicit > "$LOCKFILE_DIR/conda-explicit-linux-64.txt" 2>/dev/null || true
fi
python3 -c '
import datetime as dt, hashlib, json, sys
from pathlib import Path

lock_dir = Path("'"$LOCKFILE_DIR"'")
def sha256(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest() if p.is_file() else ""

env_file = Path("environment.yml")
req_file = Path("app/requirements.txt")
pyp_file = Path("pyproject.toml")
pins = [l.strip() for l in (lock_dir / "constraints.txt").read_text(encoding="utf-8").splitlines() if l.strip()]
ts = dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
py_ver = sys.version.split()[0]
lines = [
    "version: 1",
    f"generated_at: \"{ts}\"",
    f"python_version: \"{py_ver}\"",
    "metadata:",
    "  sources:",
    f"    environment.yml: \"{sha256(env_file)}\"",
    f"    app/requirements.txt: \"{sha256(req_file)}\"",
    f"    pyproject.toml: \"{sha256(pyp_file)}\"",
    "  platforms:",
    "    - linux-64",
    "package_pins:",
]
for pin in pins[:500]:
    lines.append(f"  - \"{pin}\"")
(lock_dir / "conda-lock.yml").write_text("\n".join(lines) + "\n", encoding="utf-8")
'

echo "[4/5] Generating checksums.sha256..."
: > "$LOCKFILE_DIR/checksums.sha256"
find scripts app "$REPORT_DIR/summary" "$REPORT_DIR/sbom" "$REPORT_DIR/advisories" \
  -maxdepth 2 -type f ! -name '.gitkeep' 2>/dev/null | LC_ALL=C sort | while read -r f; do
  sha256sum "$f" >> "$LOCKFILE_DIR/checksums.sha256"
done
for top in Dockerfile docker-compose.yml .dockerignore environment.yml pyproject.toml; do
  if [ -f "$top" ]; then
    sha256sum "$top" >> "$LOCKFILE_DIR/checksums.sha256"
  fi
done

echo "[5/5] Generating lockfiles/manifest.json..."
python3 -c '
import datetime as dt, hashlib, json
from pathlib import Path

lock_dir = Path("'"$LOCKFILE_DIR"'")
report_dir = Path("'"$REPORT_DIR"'")
entries = []
for base_name in ("scripts", "app", "conda", "'"$LOCKFILE_DIR"'", str(report_dir / "summary"), str(report_dir / "sbom"), str(report_dir / "advisories"), str(report_dir / "raw"), str(report_dir / "sarif")):
    bp = Path(base_name)
    if not bp.is_dir():
        continue
    for p in sorted(bp.rglob("*")):
        if p.is_file() and p.name != ".gitkeep":
            entries.append({
                "path": str(p),
                "bytes": p.stat().st_size,
                "sha256": hashlib.sha256(p.read_bytes()).hexdigest(),
            })
for top in ("Dockerfile", "docker-compose.yml", ".dockerignore", "environment.yml", "pyproject.toml"):
    tp = Path(top)
    if tp.is_file():
        entries.append({
            "path": top,
            "bytes": tp.stat().st_size,
            "sha256": hashlib.sha256(tp.read_bytes()).hexdigest(),
        })
payload = {
    "generated_at": dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
    "file_count": len(entries),
    "files": entries,
}
(lock_dir / "manifest.json").write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
print(f"[OK] Generated all lockfiles & manifest ({len(entries)} files indexed)")
'
