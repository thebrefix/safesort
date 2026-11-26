# SafeSort

A collision-safe Python CLI tool that organizes cluttered folders (like `Downloads`) into clean category folders with preview mode, custom JSON rules, and SQLite-backed batch undo.

## Why SafeSort?

Most basic file-sorter scripts silently overwrite files with duplicate names or move half-finished browser downloads. SafeSort is built with safety first:

- **Zero Overwrites:** Automatically resolves filename collisions (`resume.pdf` -> `resume (1).pdf`) during both organize and undo operations.
- **Read-Only Preview (`--dry-run`):** Inspect every planned move before touching a single file, folder, or database.
- **SQLite-Backed Batch Undo (`--undo`):** Tracks every move in a hidden `.safesort_history.db` using ACID transactions so you can cleanly restore the last run.
- **Smart Filtering:** Automatically skips folders, symlinks, hidden dotfiles, and active browser downloads (`.crdownload`, `.part`, `.tmp`, `.download`).
- **Customizable Categories:** Works out of the box with built-in categories, or pass your own rules via `--config categories.json`.
- **Zero External Runtime Dependencies:** Built entirely with the Python Standard Library (`pathlib`, `shutil`, `sqlite3`, `argparse`).

## Installation

```bash
git clone [https://github.com/thebrefix/safesort.git](https://github.com/thebrefix/safesort.git)
cd safesort
python -m venv .venv
# Windows (PowerShell): .\.venv\Scripts\Activate.ps1
# Linux / macOS: source .venv/bin/activate
pip install -e .