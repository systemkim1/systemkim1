#!/usr/bin/env bash
# Rebuild the same Linux environment as the Conda test job in an isolated prefix.
set -euo pipefail
work=$(mktemp -d "${RUNNER_TEMP:-/tmp}/conda-audit.XXXXXXXX")
trap 'rm -rf -- "$work"' EXIT
function fetch_verified() {
  curl -fsSL --retry 3 "$1" -o "$work/$2"
  printf '%s  %s\n' "$3" "$work/$2" | sha256sum --check -
}
fetch_verified https://github.com/conda-forge/miniforge/releases/download/26.11.0-0/Miniforge3-Linux-x86_64.sh miniforge.sh 40056e9f80834988db372dd68fe3c62d1dde98ea1d83d47c68e3850e64d188d7
fetch_verified https://github.com/anchore/grype/releases/download/v0.124.0/grype_0.124.0_linux_amd64.tar.gz grype.tar.gz eac3d7bfde660dcf286c32da3e470e1dd957fe5fe31bf4b32967587b35fb28fe
tar -xzf "$work/grype.tar.gz" -C "$work" grype
bash "$work/miniforge.sh" -b -p "$work/forge" > "$work/install.log"
export PATH="$work:$PATH"
export GRYPE_CHECK_FOR_APP_UPDATE=false
prefix="$work/dashboard"
conda_bin="$work/forge/bin/conda"
manifest=environment.yml
if [[ "${PATCH_CYCLE:-false}" == true ]]; then
  manifest="$work/environment.yml"
  python3 conda/patch_cycle.py prepare "$manifest"
fi
"$conda_bin" env create --prefix "$prefix" --file "$manifest" --yes
if [[ "${PATCH_CYCLE:-false}" == true ]]; then
  "$prefix/bin/python" conda/patch_cycle.py resolve "$RUNNER_TEMP/patch-plan.json"
fi
bash conda/build_fixes.sh "$prefix"
"$prefix/bin/python" -m pip install --no-build-isolation --no-deps .
"$prefix/bin/python" -m pip check
"$prefix/bin/python" -m pytest -q
"$prefix/bin/python" conda/scan_installed.py
"$conda_bin" list -p "$prefix" --explicit --md5 > "$LOCKFILE_DIR/conda-explicit-linux-64.txt"
cp "$REPORT_DIR/installed/requirements.txt" "$LOCKFILE_DIR/python-installed.txt"
