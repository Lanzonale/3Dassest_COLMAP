#!/usr/bin/env python3
"""Train 3D Gaussian Splatting (wrapper around official train.py)."""
import argparse
import os
import subprocess
import sys
from pathlib import Path

from common import GS_ROOT, OUTPUT_DIR, SCENE_DIR, default_output_name


def main() -> None:
    parser = argparse.ArgumentParser(description="Train 3DGS model")
    parser.add_argument("-s", "--source", type=Path, default=SCENE_DIR)
    parser.add_argument("-m", "--model", type=Path, default=None)
    parser.add_argument("--iterations", type=int, default=30000)
    parser.add_argument("--gpu", type=str, default=os.environ.get("CUDA_VISIBLE_DEVICES", "0"))
    parser.add_argument("--white_background", action="store_true")
    args, extra = parser.parse_known_args()

    if not GS_ROOT.is_dir():
        raise SystemExit(
            f"gaussian-splatting not found at {GS_ROOT}. Run: bash setup_env.sh"
        )

    model_path = args.model or (OUTPUT_DIR / default_output_name())
    model_path.parent.mkdir(parents=True, exist_ok=True)

    cmd = [
        sys.executable,
        str(GS_ROOT / "train.py"),
        "-s", str(args.source.resolve()),
        "-m", str(model_path.resolve()),
        "--iterations", str(args.iterations),
    ]
    if args.white_background:
        cmd.append("--white_background")
    cmd.extend(extra)

    env = os.environ.copy()
    env["CUDA_VISIBLE_DEVICES"] = args.gpu

    print("+", " ".join(cmd))
    subprocess.run(cmd, cwd=str(GS_ROOT), env=env, check=True)
    print(f"Training complete -> {model_path}")


if __name__ == "__main__":
    main()
