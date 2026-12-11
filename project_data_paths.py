"""Resolve project media locations using the shared data_paths.json file."""
import json
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent
PATHS = json.loads((PROJECT_ROOT / "data_paths.json").read_text(encoding="utf-8"))
DATA_ROOT = (PROJECT_ROOT / PATHS["data_root"]).resolve()


def image_path(relative_path: str) -> Path:
    return DATA_ROOT / PATHS["images"] / "project_files" / relative_path


def video_path(relative_path: str) -> Path:
    return DATA_ROOT / PATHS["videos"] / relative_path


def polyp_data_yaml(relative_path: str = "full_project/datasets/polyp_v3") -> Path:
    """Locate the dataset's portable Ultralytics descriptor."""
    return image_path(relative_path) / "data.yaml"


def resolve_data_yaml(path: Path) -> Path:
    """Translate known pre-migration dataset descriptors; preserve custom paths."""
    resolved = path.resolve()
    try:
        relative = resolved.relative_to(PROJECT_ROOT.resolve()).as_posix().lower()
    except ValueError:
        return resolved
    aliases = {
        "full_project/datasets/polyp_v3/data.yaml": "full_project/datasets/polyp_v3",
        "old_data_trash/datasets/polyp_v2/data.yaml": "old_data_trash/datasets/polyp_v2",
        "old_data_trash/combined_cancer_detection_dataset/data.yaml": "old_data_trash/combined_cancer_detection_dataset",
        "old_data_trash/combined_cancer_detection_dataset_with_negatives/data.yaml": "old_data_trash/combined_cancer_detection_dataset_with_negatives",
        "old_data_trash/old model/combined_cancer_detection_dataset_with_negatives/data.yaml": "old_data_trash/combined_cancer_detection_dataset_with_negatives",
    }
    return polyp_data_yaml(aliases[relative]) if relative in aliases else resolved


def resolve_image_input(path: Path) -> Path:
    """Find a migrated project image when an old path is supplied."""
    resolved = path.resolve()
    if resolved.exists():
        return resolved
    try:
        relative = resolved.relative_to(PROJECT_ROOT.resolve())
    except ValueError:
        return resolved
    moved = image_path(relative.as_posix())
    return moved if moved.is_file() else resolved
