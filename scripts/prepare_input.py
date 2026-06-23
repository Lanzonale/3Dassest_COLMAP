#!/usr/bin/env python3
"""Copy pictures/*.jpg into <scene>/input/ as 0001.jpg, 0002.jpg, ..."""
import argparse
import shutil
from pathlib import Path

from common import INPUT_DIR, PICTURES_DIR, SCENE_DIR


def main() -> None:
    parser = argparse.ArgumentParser(description="Prepare scene/input from pictures/")
    parser.add_argument("--pictures-dir", type=Path, default=PICTURES_DIR)
    parser.add_argument("--scene-dir", type=Path, default=SCENE_DIR)
    parser.add_argument("--digits", type=int, default=4)
    args = parser.parse_args()

    input_dir = args.scene_dir / "input"
    input_dir.mkdir(parents=True, exist_ok=True)

    jpgs = sorted(args.pictures_dir.glob("*.jpg")) + sorted(args.pictures_dir.glob("*.JPG"))
    if not jpgs:
        raise SystemExit(f"No JPG in {args.pictures_dir}")

    for i, src in enumerate(jpgs, start=1):
        dst = input_dir / f"{i:0{args.digits}d}.jpg"
        shutil.copy2(src, dst)

    print(f"Copied {len(jpgs)} images -> {input_dir}")


if __name__ == "__main__":
    main()
