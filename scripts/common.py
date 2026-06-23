"""Shared paths for the 3Dassets pipeline."""
from pathlib import Path
import os

REPO_ROOT = Path(__file__).resolve().parents[1]
SCENE_NAME = os.environ.get("SCENE_NAME", "figure_A")
SCENE_DIR = REPO_ROOT / SCENE_NAME
INPUT_DIR = SCENE_DIR / "input"
PICTURES_DIR = REPO_ROOT / "pictures"
OUTPUT_DIR = REPO_ROOT / "output"
MODELS_DIR = REPO_ROOT / "models"

GS_ROOT = Path(os.environ.get(
    "GS_ROOT",
    REPO_ROOT / "external" / "gaussian-splatting",
))


def default_output_name(scene: str = SCENE_NAME) -> str:
    return f"{scene}_3dgs"
