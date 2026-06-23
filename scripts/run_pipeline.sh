#!/usr/bin/env bash
# Full pipeline: prepare input -> COLMAP -> train -> render
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"

PYTHON="${PYTHON:-python3}"
SCENE="${SCENE:-figure_A}"
GPU="${GPU:-0}"
ITERATIONS="${ITERATIONS:-30000}"

export CUDA_VISIBLE_DEVICES="$GPU"

echo "=== [1/4] Prepare input ==="
$PYTHON scripts/prepare_input.py --scene-dir "$ROOT/$SCENE"

echo "=== [2/4] COLMAP ==="
$PYTHON scripts/run_colmap.py -s "$ROOT/$SCENE" --no_gpu

echo "=== [3/4] Train 3DGS (${ITERATIONS} iter) ==="
$PYTHON scripts/train.py -s "$ROOT/$SCENE" --iterations "$ITERATIONS" --gpu "$GPU"

echo "=== [4/4] Render ==="
$PYTHON scripts/render.py --gpu "$GPU"

echo "Done. Model: $ROOT/output/${SCENE}_3dgs/point_cloud/iteration_${ITERATIONS}/point_cloud.ply"
