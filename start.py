from __future__ import annotations

import importlib.util
import os
from pathlib import Path
import subprocess
import sys
import time

# Terminal ANSI color codes
GREEN = "\033[92m" #Bright Green.
RED = "\033[91m" #Bright Red.
YELLOW = "\033[93m" #Bright Yellow.
CYAN = "\033[96m" #Bright Cyan.
BOLD = "\033[1m" #Bold.
RESET = "\033[0m" #Reset.

# for future library dependencies (e.g. ["colorama", "rich"])
REQUIRED_PACKAGES: list[str] = []
# Check termus for android only.
IS_TERMUX = "TERMUX_VERSION" in os.environ or Path("/data/data/com.termux").exists()


def setup_termux_storage() -> None:
    """Request Android storage permission in Termux if not already granted."""
    shared_storage = Path.home() / "storage" / "shared"
    if shared_storage.exists():
        return

    print(f"{YELLOW}Termux! Requesting Android storage permission...{RESET}")
    try:
        subprocess.run(["termux-setup-storage"], check=False)
        input(f"{CYAN}Tap 'Allow' on the Android popup, then press Enter to continue...{RESET}")
    except FileNotFoundError:
        print(f"{RED}'termux-setup-storage' command not found. Run it manually in Termux.{RESET}")
        time.sleep(2)


def check_dependencies() -> bool:
    """Verify version, storage, pip packages, and GUI availability."""
    print(f"{CYAN}Checking requirements...{RESET}")

    if sys.version_info < (3, 10):
        print(f"{RED}Python 3.10 or higher is required. You are running {sys.version.split()[0]}.{RESET}")
        sys.exit(1)

    if IS_TERMUX:
        setup_termux_storage()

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

    if IS_TERMUX:
        return False

    has_display = os.name == "nt" or sys.platform == "darwin" or bool(
        os.environ.get("DISPLAY") or os.environ.get("WAYLAND_DISPLAY")
    )
    has_tk = has_display and importlib.util.find_spec("tkinter") is not None
    if not has_tk:
        print(f"{YELLOW}GUI popup unavailable. Using terminal folder selector.{RESET}")
        time.sleep(1.5)

    return has_tk


HAS_TKINTER = check_dependencies()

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


def pick_folder_terminal() -> Path | None:
    """Handy path selector """
    shortcuts: list[tuple[str, Path]] = []

    if IS_TERMUX:
        storage = Path.home() / "storage"
        candidates = [
            ("Downloads", storage / "downloads"),
            ("Documents", storage / "shared" / "Documents"),
            ("Pictures", storage / "pictures"),
            ("DCIM (Camera)", storage / "dcim"),
            ("Movies", storage / "movies"),
            ("Music", storage / "music"),
            ("Internal Storage (/sdcard)", storage / "shared"),
        ]
        for label, path in candidates:
            if path.exists() and path.is_dir():
                shortcuts.append((label, path.resolve()))

    if shortcuts:
        print(f"\n{CYAN}{BOLD}Select a folder:{RESET}")
        for idx, (label, path) in enumerate(shortcuts, start=1):
            print(f"  {GREEN}{idx}.{RESET} {label} {YELLOW}({path}){RESET}")
        custom_idx = len(shortcuts) + 1
        print(f"  {CYAN}{custom_idx}.{RESET} Enter custom path")
        print(f"  {RED}0.{RESET} Cancel")

        pick = input(f"\nChoose folder (0-{custom_idx}): ").strip()
        if pick == "0" or not pick:
            return None
        if pick.isdigit():
            num = int(pick)
            if 1 <= num <= len(shortcuts):
                return shortcuts[num - 1][1]
            if num != custom_idx:
                print(f"{RED}Invalid choice.{RESET}")
                return None

    raw = input(f"\n{CYAN}Enter folder path (or press Enter to cancel):{RESET} ").strip().strip('"').strip("'")
    if not raw:
        return None
    folder = Path(raw).expanduser()
    if not folder.is_dir():
        print(f"{RED}Invalid folder path: {folder}{RESET}")
        return None
    return folder.resolve()


def pick_folder() -> Path | None:
    if HAS_TKINTER:
        try:
            import tkinter as tk
            from tkinter import filedialog

            root = tk.Tk()
            root.withdraw()
            root.attributes("-topmost", True)
            selected = filedialog.askdirectory(title="SafeSort - Select Folder")
            root.destroy()
            return Path(selected) if selected else None
        except Exception:
            pass

    return pick_folder_terminal()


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
    