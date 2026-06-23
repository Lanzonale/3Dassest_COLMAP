#!/usr/bin/env python3
"""Render training views from a trained 3DGS model."""
import argparse
import os
import subprocess
import sys
from pathlib import Path

from common import GS_ROOT, OUTPUT_DIR, default_output_name


def main() -> None:
    parser = argparse.ArgumentParser(description="Render 3DGS model views")
    parser.add_argument("-m", "--model", type=Path, default=None)
    parser.add_argument("--iteration", type=int, default=-1)
    parser.add_argument("--gpu", type=str, default=os.environ.get("CUDA_VISIBLE_DEVICES", "0"))
    parser.add_argument("--skip_test", action="store_true", default=True)
    args, extra = parser.parse_known_args()

    if not GS_ROOT.is_dir():
        raise SystemExit(f"gaussian-splatting not found at {GS_ROOT}")

    model_path = args.model or (OUTPUT_DIR / default_output_name())
    cmd = [
        sys.executable,
        str(GS_ROOT / "render.py"),
        "-m", str(model_path.resolve()),
        "--iteration", str(args.iteration),
        "--skip_test",
    ]
    cmd.extend(extra)

    env = os.environ.copy()
    env["CUDA_VISIBLE_DEVICES"] = args.gpu

    print("+", " ".join(cmd))
    subprocess.run(cmd, cwd=str(GS_ROOT), env=env, check=True)

    iter_name = "30000" if args.iteration == -1 else str(args.iteration)
    renders = model_path / "train" / f"ours_{iter_name}" / "renders"
    print(f"Renders -> {renders}")


if __name__ == "__main__":
    main()
