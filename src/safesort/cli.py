import argparse
from pathlib import Path
import sys

from safesort.organizer import MoveAction, organize_directory, undo_last_batch


def build_parser() -> argparse.ArgumentParser:
    """Create and configure the CLI argument parser."""
    parser = argparse.ArgumentParser(
        prog="safesort",
        description="Collision-safe folder organizer with preview mode and SQLite-backed undo.",
    )
    parser.add_argument(
        "path",
        nargs="?",
        default=".",
        type=Path,
        help="Target directory to organize (defaults to current directory).",
    )
    parser.add_argument(
        "-n",
        "--dry-run",
        action="store_true",
        help="Preview changes without moving any files.",
    )
    parser.add_argument(
        "--undo",
        action="store_true",
        help="Restore files from the most recent organize run.",
    )
    parser.add_argument(
        "-c",
        "--config",
        type=Path,
        default=None,
        help="Path to a custom categories JSON file.",
    )
    return parser


def print_actions(actions: list[MoveAction], target_dir: Path) -> None:
    """Print each file action and a final summary."""
    if not actions:
        print("Nothing to do.")
        return

    counts: dict[str, int] = {}
    for action in actions:
        counts[action.status] = counts.get(action.status, 0) + 1
        tag = action.status.upper()
        try:
            src_label = action.source.relative_to(target_dir)
        except ValueError:
            src_label = action.source
        try:
            dst_label = action.destination.relative_to(target_dir)
        except ValueError:
            dst_label = action.destination

        line = f"[{tag}] {src_label} -> {dst_label}"
        if action.message:
            line += f" ({action.message})"
        print(line)

    summary = ", ".join(f"{status}: {count}" for status, count in counts.items())
    print(f"\nDone ({summary}).")


def main(argv: list[str] | None = None) -> int:
    """CLI entry point. Returns 0 on success, 1 on error."""
    parser = build_parser()
    args = parser.parse_args(argv)
    target_dir = args.path.resolve()

    try:
        if args.undo:
            actions = undo_last_batch(target_dir, dry_run=args.dry_run)
        else:
            actions = organize_directory(
                target_dir,
                dry_run=args.dry_run,
                config_path=args.config,
            )
    except (FileNotFoundError, NotADirectoryError, ValueError) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1

    print_actions(actions, target_dir)
    has_errors = any(action.status == "error" for action in actions)
    return 1 if has_errors else 0


if __name__ == "__main__":
    raise SystemExit(main())