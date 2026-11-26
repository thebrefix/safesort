import json
from pathlib import Path

DEFAULT_CATEGORY = "Others"

IGNORED_EXTENSIONS: set[str] = {
    ".crdownload",
    ".part",
    ".tmp",
    ".download",
}

DEFAULT_CATEGORIES: dict[str, set[str]] = {
    "Documents": {".pdf", ".doc", ".docx", ".txt", ".rtf", ".odt", ".xls", ".xlsx", ".csv", ".ppt", ".pptx"},
    "Images": {".jpg", ".jpeg", ".png", ".gif", ".webp", ".svg", ".bmp", ".ico"},
    "Videos": {".mp4", ".mkv", ".avi", ".mov", ".wmv", ".webm"},
    "Audio": {".mp3", ".wav", ".aac", ".flac", ".ogg", ".m4a"},
    "Archives": {".zip", ".rar", ".7z", ".tar", ".gz", ".bz2"},
    "Installers": {".exe", ".msi", ".dmg", ".pkg", ".deb", ".apk"},
    "Code": {".py", ".js", ".ts", ".html", ".css", ".json", ".sql", ".sh", ".bat"},
}


def _normalize_extension(ext: str) -> str:
    cleaned = ext.strip().lower()
    if cleaned and not cleaned.startswith("."):
        cleaned = f".{cleaned}"
    return cleaned


def load_categories(config_path: Path | None = None) -> dict[str, set[str]]:
    """Load category mappings from a JSON file, or return defaults."""
    if config_path is None:
        return {cat: set(exts) for cat, exts in DEFAULT_CATEGORIES.items()}

    if not config_path.exists():
        raise FileNotFoundError(f"Config file not found: {config_path}")

    with config_path.open("r", encoding="utf-8") as f:
        raw_data = json.load(f)

    if not isinstance(raw_data, dict):
        raise ValueError("Config JSON must be a dictionary of {category: [extensions]}.")

    categories: dict[str, set[str]] = {}
    for category, extensions in raw_data.items():
        if not isinstance(extensions, list):
            raise ValueError(f"Extensions for '{category}' must be a list.")
        categories[category.strip()] = {
            _normalize_extension(ext) for ext in extensions if isinstance(ext, str) and ext.strip()
        }
    return categories


def build_extension_map(categories: dict[str, set[str]]) -> dict[str, str]:
    """Invert {category: {exts}} into {ext: category} for O(1) lookup."""
    ext_map: dict[str, str] = {}
    for category, extensions in categories.items():
        for ext in extensions:
            ext_map[ext] = category
    return ext_map