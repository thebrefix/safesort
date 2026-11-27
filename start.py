import os
from pathlib import Path
import sys
import time
import tkinter as tk
from tkinter import filedialog

SRC_DIR = Path(__file__).resolve().parent / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from safesort.organizer import get_files, organize_folder, undo_folder


def clear_screen() -> None:
    os.system("cls" if os.name == "nt" else "clear")


def pick_folder() -> Path | None:
    root = tk.Tk()
    root.withdraw()
    root.attributes("-topmost", True)
    selected = filedialog.askdirectory(title="SafeSort - Select Folder")
    root.destroy()
    return Path(selected) if selected else None


def start_organize() -> Path | None:
    folder = pick_folder()
    if not folder:
        print("\nNo folder selected.")
        time.sleep(3)
        return None

    files = get_files(folder)
    if not files:
        print(f"\nNo files found to organize in: {folder}")
        time.sleep(3)
        return None

    print(f"\nSelected: {folder}")
    print(f"Found {len(files)} file(s):")
    for f in files:
        print(f"  - {f.name}")

    confirm = input("\nType 'yes' to organize, or 'no' to cancel: ").strip().lower()
    if confirm not in ("yes", "y"):
        print("Cancelled.")
        time.sleep(2)
        return None

    print()
    moved = organize_folder(folder)
    print(f"\nOrganized {moved} file(s)! Returning to menu in 5 seconds...")
    time.sleep(5)
    return folder


def start_undo(last_folder: Path | None) -> None:
    folder = last_folder if last_folder else pick_folder()
    if not folder:
        print("\nNo folder selected.")
        time.sleep(3)
        return

    print(f"\nTarget folder for Undo: {folder}")
    confirm = input("Type 'yes' to restore last organized files, or 'no' to cancel: ").strip().lower()
    if confirm not in ("yes", "y"):
        print("Undo cancelled.")
        time.sleep(2)
        return

    print()
    restored = undo_folder(folder)
    if restored == 0:
        print("Nothing to undo in this folder.")
    else:
        print(f"\nRestored {restored} file(s)! Returning to menu in 5 seconds...")
    time.sleep(5)


def main() -> None:
    last_folder: Path | None = None

    while True:
        clear_screen()
        print("===============================")
        print("      SafeSort Organizer")
        print("===============================")
        print("  1. Start (Organize Folder)")
        print("  2. Undo (Restore Files)")
        print("  3. Exit")
        print("===============================")

        choice = input("\nChoose an option (1/2/3): ").strip()

        if choice == "1":
            result = start_organize()
            if result:
                last_folder = result
        elif choice == "2":
            start_undo(last_folder)
        elif choice == "3":
            print("\nExiting SafeSort.")
            break
        else:
            print("\nInvalid option. Enter 1, 2, or 3.")
            time.sleep(2)


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\nExiting SafeSort.")