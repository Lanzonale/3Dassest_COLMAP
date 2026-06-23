#!/usr/bin/env python3
"""
COLMAP conversion for 3DGS (based on gaussian-splatting/convert.py).

Fixes COLMAP 3.4 compatibility: mapper uses --export_path instead of --output_path.
"""
import argparse
import logging
import os
import shutil
import subprocess
import sys
from pathlib import Path

from common import SCENE_DIR


def run(cmd: list[str]) -> None:
    print("+", " ".join(cmd))
    subprocess.run(cmd, check=True)


def mapper_output_flag(colmap_exe: str) -> str:
    """COLMAP 3.4 uses --export_path; newer versions use --output_path."""
    help_text = subprocess.run(
        [colmap_exe, "mapper", "-h"],
        capture_output=True,
        text=True,
    ).stdout
    if "--export_path" in help_text:
        return "--export_path"
    return "--output_path"


def main() -> None:
    parser = argparse.ArgumentParser(description="COLMAP SfM + undistort for 3DGS")
    parser.add_argument("-s", "--source_path", type=Path, default=SCENE_DIR)
    parser.add_argument("--colmap_executable", default="colmap")
    parser.add_argument("--camera", default="OPENCV")
    parser.add_argument("--no_gpu", action="store_true")
    parser.add_argument("--skip_matching", action="store_true")
    parser.add_argument("--resize", action="store_true")
    parser.add_argument("--magick_executable", default="magick")
    args = parser.parse_args()

    scene = args.source_path.resolve()
    colmap = args.colmap_executable
    use_gpu = "0" if args.no_gpu else "1"
    input_path = scene / "input"

    if not input_path.is_dir() or not any(input_path.glob("*.jpg")):
        raise SystemExit(f"Missing images in {input_path}")

    if not args.skip_matching:
        (scene / "distorted" / "sparse").mkdir(parents=True, exist_ok=True)

        run([
            colmap, "feature_extractor",
            "--database_path", str(scene / "distorted" / "database.db"),
            "--image_path", str(input_path),
            "--ImageReader.single_camera", "1",
            "--ImageReader.camera_model", args.camera,
            "--SiftExtraction.use_gpu", use_gpu,
        ])

        run([
            colmap, "exhaustive_matcher",
            "--database_path", str(scene / "distorted" / "database.db"),
            "--SiftMatching.use_gpu", use_gpu,
        ])

        mapper_flag = mapper_output_flag(colmap)
        mapper_cmd = [
            colmap, "mapper",
            "--database_path", str(scene / "distorted" / "database.db"),
            "--image_path", str(input_path),
            mapper_flag, str(scene / "distorted" / "sparse"),
        ]
        # tolerance flag not supported on COLMAP 3.4
        help_text = subprocess.run(
            [colmap, "mapper", "-h"], capture_output=True, text=True
        ).stdout
        if "ba_global_function_tolerance" in help_text:
            mapper_cmd.append("--Mapper.ba_global_function_tolerance=0.000001")
        run(mapper_cmd)

    run([
        colmap, "image_undistorter",
        "--image_path", str(input_path),
        "--input_path", str(scene / "distorted" / "sparse" / "0"),
        "--output_path", str(scene),
        "--output_type", "COLMAP",
    ])

    sparse_dir = scene / "sparse"
    (sparse_dir / "0").mkdir(parents=True, exist_ok=True)
    for item in sparse_dir.iterdir():
        if item.name == "0":
            continue
        shutil.move(str(item), str(sparse_dir / "0" / item.name))

    required = [
        sparse_dir / "0" / "cameras.bin",
        sparse_dir / "0" / "images.bin",
        sparse_dir / "0" / "points3D.bin",
    ]
    for p in required:
        if not p.is_file():
            raise SystemExit(f"COLMAP failed: missing {p}")

    if args.resize:
        magick = args.magick_executable
        for scale, sub in [(50, "images_2"), (25, "images_4"), (12.5, "images_8")]:
            out = scene / sub
            out.mkdir(exist_ok=True)
            for img in (scene / "images").iterdir():
                dest = out / img.name
                shutil.copy2(img, dest)
                run([magick, "mogrify", "-resize", f"{scale}%", str(dest)])

    print("COLMAP done:", scene)
    print("  sparse/0/cameras.bin, images.bin, points3D.bin OK")


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    main()
