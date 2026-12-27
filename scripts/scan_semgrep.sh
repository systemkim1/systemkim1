#!/usr/bin/env bash
# Run the official Linux OSS engine without installing Semgrep's Python frontend.
set -euo pipefail
work=$(mktemp -d)
trap 'rm -rf -- "$work"' EXIT
report="${REPORT_DIR:-security-reports}"
mkdir -p "$report/raw" "$report/sarif"
python3 -m pip download --no-deps --only-binary=:all: --dest "$work" 'semgrep==1.190.0'
python3 - "$work" <<'PY'
import hashlib
from pathlib import Path
import sys
import zipfile

dest = Path(sys.argv[1])
wheel, = dest.glob("*.whl")
if hashlib.sha256(wheel.read_bytes()).hexdigest() != "6a93bd55b979c9bbb9297bc30d6df287e38ddb77fc4102ea03247075d751cadb":
    raise SystemExit("Unexpected Semgrep Linux x86_64 wheel digest")
with zipfile.ZipFile(wheel) as z:
    base, = (n[:-len("semgrep-core")] for n in z.namelist() if n.endswith("/semgrep/bin/semgrep-core"))
    exe = dest / "osemgrep"
    exe.write_bytes(z.read(base + "semgrep-core"))
    exe.chmod(0o700)
    libs = dest / "libs"
    libs.mkdir()
    for name in z.namelist():
        if name.startswith(base + "libs/") and not name.endswith("/"):
            (libs / Path(name).name).write_bytes(z.read(name))
wheel.unlink()
PY
scan() {
  # The engine uses $ORIGIN/libs. Keep host tools on their own glibc.
  "$work/osemgrep" scan --experimental --config auto \
    --exclude "$report" --exclude scripts "$@" .
}
scan --json > "$work/report.json"
scan --sarif > "$work/report.sarif"
python3 - "$work" <<'PY'
import json, sys
from pathlib import Path
work = Path(sys.argv[1])
scan = json.loads((work / "report.json").read_text())
paths = scan["paths"]["scanned"]
if not paths or not any(p.endswith("app/server.py") for p in paths):
    raise SystemExit("Semgrep did not scan the application")
if not json.loads((work / "report.sarif").read_text())["runs"]:
    raise SystemExit("Semgrep SARIF output is empty")
print("Semgrep OSS scanned", len(paths), "files")
PY
cp "$work/report.json" "$report/raw/semgrep.json"
cp "$work/report.sarif" "$report/sarif/semgrep.sarif"

