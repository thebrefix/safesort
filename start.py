import os
from pathlib import Path
import sys
import time
import tkinter as tk
from tkinter import filedialog

# Allow running `python start.py` right after `git clone` without `pip install`
SRC_DIR = Path(__file__).resolve().parent / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from safesort.cli import print_actions
from safesort.organizer import organize_directory, undo_last_batch


def clear_screen() -> None:
    """Clear the terminal screen on Windows, Linux, or macOS."""
    os.system("cls" if os.name == "nt" else "clear")


def wait_and_return(seconds: int = 5) -> None:
    """Show a countdown and return to the main menu."""
    print(f"\nReturning to main menu in {seconds} seconds...")
    time.sleep(seconds)


def pick_folder() -> Path | None:
    """Open native folder selector to pick a target directory."""
    root = tk.Tk()
    root.withdraw()
    root.attributes("-topmost", True)
    selected = filedialog.askdirectory(title="SafeSort - Select Folder")
    root.destroy()
    return Path(selected) if selected else None


def handle_organize() -> Path | None:
    """Flow for Option 1: Select folder -> Preview -> Confirm yes -> Organize."""
    print("\nOpening folder selector...")
    target_dir = pick_folder()
    if target_dir is None:
        print("No folder selected.")
        wait_and_return(3)
        return None

    print(f"\nSelected folder: {target_dir}")
    planned = organize_directory(target_dir, dry_run=True)

    if not planned:
        print("Nothing to organize in this folder.")
        wait_and_return(3)
        return None

    print(f"\nPreview: Found {len(planned)} file(s) to organize:\n")
    print_actions(planned, target_dir)

    choice = input("\nType 'yes' to organize, or 'no' to cancel: ").strip().lower()
    if choice not in ("yes", "y"):
        print("Cancelled. No files were moved.")
        wait_and_return(3)
        return None

    print("\nOrganizing files...")
    results = organize_directory(target_dir, dry_run=False)
    print_actions(results, target_dir)

    moved_count = sum(1 for a in results if a.status == "moved")
    print(f"\nSuccess! {moved_count} file(s) organized cleanly.")
    wait_and_return(5)
    return target_dir


def handle_undo(last_dir: Path | None) -> None:
    """Flow for Option 2: Preview undo -> Confirm yes -> Restore files."""
    if last_dir is not None:
        target_dir = last_dir
        print(f"\nTarget folder for Undo: {target_dir}")
    else:
        print("\nSelect the folder you want to undo...")
        target_dir = pick_folder()
        if target_dir is None:
            print("No folder selected.")
            wait_and_return(3)
            return

    planned = undo_last_batch(target_dir, dry_run=True)
    if not planned:
        print("Nothing to undo in this folder.")
        wait_and_return(3)
        return

    print(f"\nUndo Preview: {len(planned)} file(s) will be restored:\n")
    print_actions(planned, target_dir)

    choice = input("\nType 'yes' to restore all files, or 'no' to cancel: ").strip().lower()
    if choice not in ("yes", "y"):
        print("Undo cancelled.")
        wait_and_return(3)
        return

    print("\nRestoring files...")
    results = undo_last_batch(target_dir, dry_run=False)
    print_actions(results, target_dir)

    restored_count = sum(1 for a in results if a.status == "restored")
    print(f"\nSuccess! {restored_count} file(s) restored to original locations.")
    wait_and_return(5)


def main() -> None:
    last_organized_dir: Path | None = None

    while True:
        clear_screen()
        print("==========================================")
        print("   SafeSort - Collision-Safe Organizer")
        print("==========================================")
        print("  1. Start (Organize a folder)")
        print("  2. Undo (Restore last organized folder)")
        print("  3. Exit")
        print("==========================================")

        option = input("\nSelect an option (1/2/3): ").strip()

        if option == "1":
            organized_dir = handle_organize()
            if organized_dir is not None:
                last_organized_dir = organized_dir
        elif option == "2":
            handle_undo(last_organized_dir)
        elif option == "3":
            print("\nExiting SafeSort. Back to your directory!")
            break
        else:
            print("\nInvalid option. Please enter 1, 2, or 3.")
            time.sleep(2)


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\nExiting SafeSort.")