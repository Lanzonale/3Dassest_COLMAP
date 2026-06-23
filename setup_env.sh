#!/usr/bin/env bash
# Setup Python venv + clone gaussian-splatting + build CUDA extensions.
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
VENV="${VENV:-$ROOT/.venv}"
GS_ROOT="${GS_ROOT:-$ROOT/external/gaussian-splatting}"
CUDA_HOME="${CUDA_HOME:-/usr/local/cuda-11.6}"

echo "[1/5] Clone gaussian-splatting -> $GS_ROOT"
if [ ! -d "$GS_ROOT/.git" ]; then
  mkdir -p "$(dirname "$GS_ROOT")"
  git clone https://github.com/graphdeco-inria/gaussian-splatting --recursive "$GS_ROOT"
fi

echo "[2/5] Create venv -> $VENV"
python3 -m venv "$VENV"
source "$VENV/bin/activate"
pip install -U pip wheel

echo "[3/5] Install Python requirements"
pip install -r "$ROOT/requirements.txt"

echo "[4/5] Build CUDA extensions (CUDA_HOME=$CUDA_HOME)"
export CUDA_HOME
export PATH="$CUDA_HOME/bin:$PATH"
pip install --no-build-isolation "$GS_ROOT/submodules/simple-knn"
pip install --no-build-isolation "$GS_ROOT/submodules/diff-gaussian-rasterization"

echo "[5/5] Done."
echo "  export GS_ROOT=$GS_ROOT"
echo "  source $VENV/bin/activate"
echo "  colmap -h    # system package, apt install colmap"
