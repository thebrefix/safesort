from dataclasses import dataclass
from pathlib import Path

from safesort.config import (
    DEFAULT_CATEGORY,
    IGNORED_EXTENSIONS,
    build_extension_map,
    load_categories,
)


@dataclass(frozen=True)
class ScannedFile:
    path: Path
    category: str


def classify_file(file_path: Path, ext_map: dict[str, str]) -> str:
    """Return the category name for a file based on its lowercase extension."""
    ext = file_path.suffix.lower()
    return ext_map.get(ext, DEFAULT_CATEGORY)


def should_skip(path: Path, ignored_extensions: set[str] = IGNORED_EXTENSIONS) -> bool:
    """Return True if the path is not a regular safe file to organize."""
    if path.is_symlink() or not path.is_file():
        return True
    if path.name.startswith("."):
        return True
    if path.suffix.lower() in ignored_extensions:
        return True
    return False


def scan_directory(
    target_dir: Path,
    ext_map: dict[str, str] | None = None,
) -> list[ScannedFile]:
    """Scan top-level files in target_dir and classify them into categories."""
    if not target_dir.exists():
        raise FileNotFoundError(f"Directory not found: {target_dir}")
    if not target_dir.is_dir():
        raise NotADirectoryError(f"Path is not a directory: {target_dir}")

    if ext_map is None:
        ext_map = build_extension_map(load_categories())

    results: list[ScannedFile] = []
    for entry in sorted(target_dir.iterdir()):
        if should_skip(entry):
            continue
        category = classify_file(entry, ext_map)
        results.append(ScannedFile(path=entry, category=category))

    return results