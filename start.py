from __future__ import annotations

import importlib.util
import os
from pathlib import Path
import subprocess
import sys
import time

# Terminal ANSI color codes
GREEN = "\033[92m"
RED = "\033[91m"
YELLOW = "\033[93m"
CYAN = "\033[96m"
BOLD = "\033[1m"
RESET = "\033[0m"

# Add any external pip packages here in the future (e.g. ["colorama", "rich"])
REQUIRED_PACKAGES: list[str] = []


def check_dependencies() -> bool:
    """Verify Python version, auto-install missing pip packages, and check tkinter."""
    print(f"{CYAN}Checking requirements...{RESET}")

    if sys.version_info < (3, 10):
        print(f"{RED}Python 3.10 or higher is required. You are running {sys.version.split()[0]}.{RESET}")
        sys.exit(1)

    for package in REQUIRED_PACKAGES:
        if importlib.util.find_spec(package) is None:
            print(f"{YELLOW}Missing '{package}'. Installing automatically...{RESET}")
            try:
                subprocess.check_call(
                    [sys.executable, "-m", "pip", "install", package],
                    stdout=subprocess.DEVNULL,
                )
                print(f"{GREEN}Installed '{package}' successfully.{RESET}")
            except subprocess.CalledProcessError:
                print(f"{RED}Failed to install '{package}'. Please run: pip install {package}{RESET}")
                sys.exit(1)

    has_tk = importlib.util.find_spec("tkinter") is not None
    if not has_tk:
        print(f"{YELLOW}Note: 'tkinter' not found. Switching to terminal path input mode.{RESET}")
        time.sleep(2)

    return has_tk


HAS_TKINTER = check_dependencies()
if HAS_TKINTER:
    import tkinter as tk
    from tkinter import filedialog

SRC_DIR = Path(__file__).resolve().parent / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from safesort.organizer import get_files, organize_folder, undo_folder

BANNER = rf"""{GREEN}{BOLD}
  ____         __       ____             _
 / ___|  __ _ / _| ___ / ___|  ___  _ __| |_
 \___ \ / _` | |_ / _ \\___ \ / _ \| '__| __|
  ___) | (_| |  _|  __/ ___) | (_) | |  | |_
 |____/ \__,_|_|  \___||____/ \___/|_|   \__|
               Built by Vishal
{RESET}"""


def clear_screen() -> None:
    os.system("cls" if os.name == "nt" else "clear")


def pick_folder() -> Path | None:
    if HAS_TKINTER:
        root = tk.Tk()
        root.withdraw()
        root.attributes("-topmost", True)
        selected = filedialog.askdirectory(title="SafeSort - Select Folder")
        root.destroy()
        return Path(selected) if selected else None

    raw = input(f"\n{CYAN}Enter folder path (or press Enter to cancel):{RESET} ").strip().strip('"')
    if not raw:
        return None
    folder = Path(raw).expanduser()
    if not folder.is_dir():
        print(f"{RED}Invalid folder path: {folder}{RESET}")
        return None
    return folder


def start_organize() -> Path | None:
    folder = pick_folder()
    if not folder:
        print(f"\n{RED}No folder selected.{RESET}")
        time.sleep(3)
        return None

    files = get_files(folder)
    if not files:
        print(f"\n{YELLOW}No files found to organize in: {folder}{RESET}")
        time.sleep(3)
        return None

    print(f"\n{CYAN}Selected:{RESET} {folder}")
    print(f"{CYAN}Found {len(files)} file(s):{RESET}")
    for f in files:
        print(f"  - {f.name}")

    confirm = input(
        f"\nType {GREEN}{BOLD}'yes'{RESET} to organize, or {RED}{BOLD}'no'{RESET} to cancel: "
    ).strip().lower()
    if confirm not in ("yes", "y"):
        print(f"{RED}Cancelled.{RESET}")
        time.sleep(2)
        return None

    print()
    moved = organize_folder(folder)
    print(f"\n{GREEN}{BOLD}Organized {moved} file(s)!{RESET} Returning to menu in 5 seconds...")
    time.sleep(5)
    return folder


def start_undo(last_folder: Path | None) -> None:
    folder = last_folder if last_folder else pick_folder()
    if not folder:
        print(f"\n{RED}No folder selected.{RESET}")
        time.sleep(3)
        return

    print(f"\n{CYAN}Target folder for Undo:{RESET} {folder}")
    confirm = input(
        f"Type {GREEN}{BOLD}'yes'{RESET} to restore files, or {RED}{BOLD}'no'{RESET} to cancel: "
    ).strip().lower()
    if confirm not in ("yes", "y"):
        print(f"{RED}Undo cancelled.{RESET}")
        time.sleep(2)
        return

    print()
    restored = undo_folder(folder)
    if restored == 0:
        print(f"{YELLOW}Nothing to undo in this folder.{RESET}")
    else:
        print(f"\n{GREEN}{BOLD}Restored {restored} file(s)!{RESET} Returning to menu in 5 seconds...")
    time.sleep(5)


def main() -> None:
    last_folder: Path | None = None

    while True:
        clear_screen()
        print(BANNER)
        print(f"{CYAN}=============================================={RESET}")
        print(f"  {GREEN}{BOLD}1.{RESET} Start {GREEN}(Organize Folder){RESET}")
        print(f"  {YELLOW}{BOLD}2.{RESET} Undo  {YELLOW}(Restore Files){RESET}")
        print(f"  {RED}{BOLD}3.{RESET} Exit  {RED}(Quit SafeSort){RESET}")
        print(f"{CYAN}=============================================={RESET}")

        choice = input(
            f"\nChoose an option ({GREEN}1{RESET}/{YELLOW}2{RESET}/{RED}3{RESET}): "
        ).strip()

        if choice == "1":
            result = start_organize()
            if result:
                last_folder = result
        elif choice == "2":
            start_undo(last_folder)
        elif choice == "3":
            print(f"\n{RED}Exiting SafeSort.{RESET}")
            break
        else:
            print(f"\n{RED}Invalid option. Enter 1, 2, or 3.{RESET}")
            time.sleep(2)


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print(f"\n{RED}Exiting SafeSort.{RESET}")