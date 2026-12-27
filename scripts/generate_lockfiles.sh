#!/usr/bin/env bash
set -euo pipefail

LOCKFILE_DIR="${LOCKFILE_DIR:-lockfiles}"
REPORT_DIR="${REPORT_DIR:-security-reports}"
mkdir -p "$LOCKFILE_DIR"

echo "[1/5] Generating Python requirements.lock.txt & constraints.txt..."
python3 -m pip freeze --all | LC_ALL=C sort > "$LOCKFILE_DIR/requirements.lock.txt"
grep -E '^[A-Za-z0-9_.-]+==' "$LOCKFILE_DIR/requirements.lock.txt" > "$LOCKFILE_DIR/constraints.txt" || cp "$LOCKFILE_DIR/requirements.lock.txt" "$LOCKFILE_DIR/constraints.txt"

echo "[2/5] Generating and checking the project uv.lock..."
(
  set -euo pipefail
  work="$(mktemp -d "$LOCKFILE_DIR/.uv-build.XXXXXXXX")"
  trap 'rm -rf -- "$work"' EXIT
  cp pyproject.toml "$work/"
  if [ -s "$LOCKFILE_DIR/uv.lock" ]; then
    cp "$LOCKFILE_DIR/uv.lock" "$work/uv.lock"
  fi
  uv lock --project "$work" --python "$(command -v python3)"
  uv lock --project "$work" --check --offline
  mv -f "$work/uv.lock" "$LOCKFILE_DIR/uv.lock"
)

echo "[3/5] Generating conda-lock.yml..."
if [ -n "${CONDA_PREFIX:-}" ] && command -v conda >/dev/null 2>&1; then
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
inventory = Path("'"$REPORT_DIR"'") / "installed/inventory.json"
if not inventory.is_file():
    raise SystemExit("Run conda/audit_linux.sh to capture the target environment first")
packages = json.loads(inventory.read_text())
pins = [p["name"]+"="+p["version"]+"="+p["build"] for p in packages["conda"]]
ts = dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
py_ver = next(p["version"] for p in packages["conda"] if p["name"] == "python")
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
for pin in pins:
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
