#!/usr/bin/env python3
"""Batch convert HEIC images in pictures/ to numbered JPG (001.jpg, 002.jpg, ...)."""
import argparse
from pathlib import Path

import pillow_heif
from PIL import Image

from common import PICTURES_DIR


def convert_heic(src: Path, dst: Path, quality: int) -> None:
    img = Image.open(src)
    if img.mode in ("RGBA", "P"):
        img = img.convert("RGB")
    img.save(dst, "JPEG", quality=quality)


def main() -> None:
    parser = argparse.ArgumentParser(description="HEIC -> JPG in pictures/")
    parser.add_argument("--input-dir", type=Path, default=PICTURES_DIR)
    parser.add_argument("--quality", type=int, default=95)
    parser.add_argument("--remove-heic", action="store_true")
    args = parser.parse_args()

    pillow_heif.register_heif_opener()
    args.input_dir.mkdir(parents=True, exist_ok=True)

    heic_files = sorted(args.input_dir.glob("*.heic")) + sorted(args.input_dir.glob("*.HEIC"))
    if not heic_files:
        print(f"No HEIC files in {args.input_dir}")
        return

    width = max(3, len(str(len(heic_files))))
    for i, src in enumerate(heic_files, start=1):
        dst = args.input_dir / f"{i:0{width}d}.jpg"
        convert_heic(src, dst, args.quality)
        print(f"{src.name} -> {dst.name}")
        if args.remove_heic:
            src.unlink()

    print(f"Done: {len(heic_files)} images -> {args.input_dir}")


if __name__ == "__main__":
    main()
