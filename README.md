# SafeSort

A simple Python tool to organize messy folders like `Downloads` or `Documents` into clean category folders without overwriting existing files. Works on Windows, macOS, Linux, and Android (Termux).

## Features

- Pick any folder using a native folder selector popup on desktop, or a numbered folder menu in Termux and headless terminals.
- Automatically requests Android storage permission (`termux-setup-storage`) when launched in Termux.
- Lists all detected files and asks for confirmation before moving anything.
- Never overwrites files — duplicates are automatically renamed (`file.pdf` -> `file (1).pdf`).
- Keeps track of moves in a local SQLite database (`.safesort_history.db`) so you can undo the last run anytime.
- Ignores subfolders, shortcuts, hidden files, and active browser downloads (`.crdownload`, `.part`, `.tmp`, `.download`).
- Uses only the Python standard library. No `pip install` needed.

## Supported File Types

| Category | Extensions |
| :--- | :--- |
| **Documents** | `.pdf`, `.doc`, `.docx`, `.txt`, `.xls`, `.xlsx`, `.csv`, `.ppt`, `.pptx` |
| **Images** | `.jpg`, `.jpeg`, `.png`, `.gif`, `.webp`, `.svg`, `.bmp`, `.ico` |
| **Videos** | `.mp4`, `.mkv`, `.avi`, `.mov`, `.wmv`, `.webm` |
| **Audio** | `.mp3`, `.wav`, `.aac`, `.flac`, `.ogg`, `.m4a` |
| **Archives** | `.zip`, `.rar`, `.7z`, `.tar`, `.gz` |
| **Installers** | `.exe`, `.msi`, `.dmg`, `.pkg`, `.deb`, `.apk` |
| **Code** | `.py`, `.js`, `.ts`, `.html`, `.css`, `.json`, `.sql`, `.sh`, `.bat` |
| **Others** | Any other file type |

## Requirements

- Python 3.10 or higher

## How to Run

### Step 1: Clone the repository
Downloads the SafeSort project files from GitHub into a new `safesort` folder on your computer or phone.

```bash
git clone https://github.com/thebrefix/safesort
```

### Step 2: Open the project folder
Moves your terminal inside the downloaded `safesort` folder so you can run the script.

```bash
cd safesort
```

### Step 3: Start the tool
Launches the interactive SafeSort menu where you can pick a folder to organize, undo the last run, or exit.

```bash
python start.py
```

*(On Linux, macOS, or Termux, run `python3 start.py` instead.)*

## Menu Options

1. **Start** — Opens the folder selector, shows the files found, and organizes them after you type `yes`.
2. **Undo** — Restores files from the last organized run and removes empty category folders.
3. **Exit** — Closes the tool and returns to your terminal.

## Project Structure

```text
safesort/
├── start.py
├── src/safesort/
│   ├── organizer.py
│   └── history.py
└── pyproject.toml
```

## License

MIT — see [LICENSE](LICENSE).