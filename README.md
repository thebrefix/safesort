# SafeSort

A simple Python tool to organize messy folders like `Downloads` or `Documents` into clean category folders without overwriting existing files.

## Features

- Pick any folder using a native folder selector popup.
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

Clone the repository and run `start.py`:

```bash
git clone [https://github.com/thebrefix/safesort.git](https://github.com/thebrefix/safesort.git)
cd safesort
python start.py