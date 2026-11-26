from dataclasses import dataclass
from pathlib import Path
import shutil

from safesort.config import build_extension_map, load_categories
from safesort.history import HistoryStore, generate_batch_id
from safesort.scanner import scan_directory

HISTORY_DB_NAME = ".safesort_history.db"


@dataclass(frozen=True)
class MoveAction:
    source: Path
    destination: Path
    category: str
    status: str  # "planned", "moved", "restored", "skipped", "error"
    message: str = ""


def resolve_collision(dest_path: Path, reserved: set[Path] | None = None) -> Path:
    """Return a non-colliding destination path by appending (1), (2), etc."""
    reserved_paths = reserved if reserved is not None else set()
    candidate = dest_path
    counter = 1

    while candidate.exists() or candidate in reserved_paths:
        candidate = dest_path.with_name(f"{dest_path.stem} ({counter}){dest_path.suffix}")
        counter += 1

    return candidate


def organize_directory(
    target_dir: Path,
    dry_run: bool = False,
    config_path: Path | None = None,
) -> list[MoveAction]:
    """Organize files in target_dir into category folders safely."""
    target_dir = target_dir.resolve()
    categories = load_categories(config_path)
    ext_map = build_extension_map(categories)
    scanned_files = scan_directory(target_dir, ext_map)

    if not scanned_files:
        return []

    store = None if dry_run else HistoryStore(target_dir / HISTORY_DB_NAME)
    batch_id = generate_batch_id()
    reserved: set[Path] = set()
    actions: list[MoveAction] = []

    for item in scanned_files:
        category_dir = target_dir / item.category
        dest_path = resolve_collision(category_dir / item.path.name, reserved)
        reserved.add(dest_path)

        if dry_run:
            actions.append(
                MoveAction(
                    source=item.path,
                    destination=dest_path,
                    category=item.category,
                    status="planned",
                )
            )
            continue

        try:
            category_dir.mkdir(parents=True, exist_ok=True)
            shutil.move(str(item.path), str(dest_path))
            assert store is not None
            store.record_move(batch_id, item.path, dest_path)
            actions.append(
                MoveAction(
                    source=item.path,
                    destination=dest_path,
                    category=item.category,
                    status="moved",
                )
            )
        except OSError as exc:
            actions.append(
                MoveAction(
                    source=item.path,
                    destination=dest_path,
                    category=item.category,
                    status="error",
                    message=str(exc),
                )
            )

    return actions


def undo_last_batch(target_dir: Path, dry_run: bool = False) -> list[MoveAction]:
    """Restore files from the most recent organize batch without overwriting."""
    target_dir = target_dir.resolve()
    db_path = target_dir / HISTORY_DB_NAME

    if not db_path.exists():
        return []

    store = HistoryStore(db_path)
    batch_id = store.get_latest_batch_id()
    if batch_id is None:
        return []

    records = store.get_batch_moves(batch_id)
    reserved: set[Path] = set()
    actions: list[MoveAction] = []

    for rec in records:
        if not rec.dest_path.exists():
            actions.append(
                MoveAction(
                    source=rec.dest_path,
                    destination=rec.source_path,
                    category="Undo",
                    status="skipped",
                    message="Moved file no longer exists",
                )
            )
            continue

        restore_path = resolve_collision(rec.source_path, reserved)
        reserved.add(restore_path)

        if dry_run:
            actions.append(
                MoveAction(
                    source=rec.dest_path,
                    destination=restore_path,
                    category="Undo",
                    status="planned",
                )
            )
            continue

        try:
            restore_path.parent.mkdir(parents=True, exist_ok=True)
            shutil.move(str(rec.dest_path), str(restore_path))
            store.mark_undone(rec.id)
            if rec.dest_path.parent != target_dir:
                try:
                    rec.dest_path.parent.rmdir()
                except OSError:
                    pass
            actions.append(
                MoveAction(
                    source=rec.dest_path,
                    destination=restore_path,
                    category="Undo",
                    status="restored",
                )
            )
        except OSError as exc:
            actions.append(
                MoveAction(
                    source=rec.dest_path,
                    destination=restore_path,
                    category="Undo",
                    status="error",
                    message=str(exc),
                )
            )

    return actions