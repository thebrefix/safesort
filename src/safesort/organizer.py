from pathlib import Path
import shutil

from safesort.history import HistoryStore, generate_batch_id

HISTORY_DB = ".safesort_history.db"
IGNORED_EXTS = {".crdownload", ".part", ".tmp", ".download"}

CATEGORIES = {
    "Documents": {".pdf", ".doc", ".docx", ".txt", ".xls", ".xlsx", ".csv", ".ppt", ".pptx"},
    "Images": {".jpg", ".jpeg", ".png", ".gif", ".webp", ".svg", ".bmp", ".ico"},
    "Videos": {".mp4", ".mkv", ".avi", ".mov", ".wmv", ".webm"},
    "Audio": {".mp3", ".wav", ".aac", ".flac", ".ogg", ".m4a"},
    "Archives": {".zip", ".rar", ".7z", ".tar", ".gz"},
    "Installers": {".exe", ".msi", ".dmg", ".pkg", ".deb", ".apk"},
    "Code": {".py", ".js", ".ts", ".html", ".css", ".json", ".sql", ".sh", ".bat"},
}


def get_category(file_path: Path) -> str:
    ext = file_path.suffix.lower()
    for category, extensions in CATEGORIES.items():
        if ext in extensions:
            return category
    return "Others"


def get_files(target_dir: Path) -> list[Path]:
    """Return all safe top-level files inside target_dir."""
    files = []
    for item in sorted(target_dir.iterdir()):
        if item.is_symlink() or not item.is_file():
            continue
        if item.name.startswith(".") or item.suffix.lower() in IGNORED_EXTS:
            continue
        files.append(item)
    return files


def safe_dest(dest: Path) -> Path:
    """Prevent overwriting by adding (1), (2), etc. if file already exists."""
    candidate = dest
    counter = 1
    while candidate.exists():
        candidate = dest.with_name(f"{dest.stem} ({counter}){dest.suffix}")
        counter += 1
    return candidate


def organize_folder(target_dir: Path) -> int:
    """Move files into category folders and record them in SQLite."""
    files = get_files(target_dir)
    if not files:
        return 0

    store = HistoryStore(target_dir / HISTORY_DB)
    batch_id = generate_batch_id()
    moved = 0

    for file_path in files:
        category = get_category(file_path)
        folder = target_dir / category
        dest = safe_dest(folder / file_path.name)

        try:
            folder.mkdir(exist_ok=True)
            shutil.move(str(file_path), str(dest))
            store.record_move(batch_id, file_path, dest)
            print(f"[MOVED] {file_path.name} -> {category}/{dest.name}")
            moved += 1
        except OSError as exc:
            print(f"[ERROR] {file_path.name} ({exc})")

    return moved


def undo_folder(target_dir: Path) -> int:
    """Restore the most recent batch of moved files safely."""
    db_path = target_dir / HISTORY_DB
    if not db_path.exists():
        return 0

    store = HistoryStore(db_path)
    moves = store.get_latest_batch()
    restored = 0

    for record_id, old_path, current_path in moves:
        if not current_path.exists():
            print(f"[SKIPPED] {current_path.name} (file not found)")
            continue

        restore_to = safe_dest(old_path)
        try:
            shutil.move(str(current_path), str(restore_to))
            store.mark_undone(record_id)
            print(f"[RESTORED] {current_path.name} -> {restore_to.name}")
            restored += 1

            # Delete category folder only if it is now empty
            if current_path.parent != target_dir:
                try:
                    current_path.parent.rmdir()
                except OSError:
                    pass
        except OSError as exc:
            print(f"[ERROR] {current_path.name} ({exc})")

    return restored