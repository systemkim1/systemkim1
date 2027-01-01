#!/usr/bin/env bash
set -euo pipefail

ENV_NAME="${CONDA_ENV_NAME:-security-dashboard}"
CONDA_ROOT="${CONDA_ROOT:-$HOME/miniconda3}"

if ! command -v conda >/dev/null 2>&1; then
  work=$(mktemp -d)
  trap 'rm -rf -- "$work"' EXIT
  INSTALLER="$work/miniforge.sh"
  curl --proto '=https' --proto-redir '=https' -fsSL --retry 3 \
    https://github.com/conda-forge/miniforge/releases/download/26.11.0-0/Miniforge3-Linux-x86_64.sh -o "$INSTALLER"
  echo "40056e9f80834988db372dd68fe3c62d1dde98ea1d83d47c68e3850e64d188d7  $INSTALLER" | sha256sum --check -
  bash "$INSTALLER" -b -p "$CONDA_ROOT"
  rm -f "$INSTALLER"
  export PATH="$CONDA_ROOT/bin:$PATH"
fi

if conda env list | awk '{print $1}' | grep -qx "$ENV_NAME"; then
  echo "[INFO] Updating existing conda env: $ENV_NAME"
  conda env update -n "$ENV_NAME" -f environment.yml --prune
else
  echo "[INFO] Creating conda env: $ENV_NAME"
  conda env create -n "$ENV_NAME" -f environment.yml
fi

if [[ $(uname -s) == Linux ]]; then
  target=$(conda run -n "$ENV_NAME" python -c 'import sys; print(sys.prefix)')
  bash conda/build_fixes.sh "$target"
fi
conda run -n "$ENV_NAME" python -m pip install --no-build-isolation -e .
if [[ $(uname -s) == Linux ]]; then
  conda run -n "$ENV_NAME" python -I -c 'from app.runtime_guard import restrict_server; restrict_server()' || {
    echo "Linux dashboard requires libseccomp.so.2 and permission to load a seccomp filter." >&2
    exit 1
  }
fi
echo "[OK] Conda server environment '$ENV_NAME' ready."
echo "     Run server: conda run -n $ENV_NAME python -I -m app.server"
