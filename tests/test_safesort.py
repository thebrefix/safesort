from pathlib import Path

from safesort.cli import main
from safesort.organizer import HISTORY_DB_NAME, organize_directory, undo_last_batch
from safesort.scanner import scan_directory


def test_scanner_skips_hidden_partial_and_folders(tmp_path: Path) -> None:
    (tmp_path / "notes.pdf").write_text("pdf data")
    (tmp_path / ".hidden.txt").write_text("secret")
    (tmp_path / "movie.mp4.crdownload").write_text("downloading")
    (tmp_path / "SubFolder").mkdir()

    scanned = scan_directory(tmp_path)

    assert len(scanned) == 1
    assert scanned[0].path.name == "notes.pdf"
    assert scanned[0].category == "Documents"


def test_dry_run_makes_no_filesystem_changes(tmp_path: Path) -> None:
    (tmp_path / "photo.JPG").write_text("image bytes")

    actions = organize_directory(tmp_path, dry_run=True)

    assert len(actions) == 1
    assert actions[0].status == "planned"
    assert (tmp_path / "photo.JPG").exists()
    assert not (tmp_path / "Images").exists()
    assert not (tmp_path / HISTORY_DB_NAME).exists()


def test_organize_never_overwrites_existing_files(tmp_path: Path) -> None:
    docs = tmp_path / "Documents"
    docs.mkdir()
    (docs / "resume.pdf").write_text("original content")
    (tmp_path / "resume.pdf").write_text("new content")

    actions = organize_directory(tmp_path)

    assert len(actions) == 1
    assert actions[0].status == "moved"
    assert (docs / "resume.pdf").read_text() == "original content"
    assert (docs / "resume (1).pdf").read_text() == "new content"


def test_undo_restores_files_safely_without_overwriting(tmp_path: Path) -> None:
    (tmp_path / "report.pdf").write_text("first version")
    organize_directory(tmp_path)

    # Simulate user downloading another file with the same name before running undo
    (tmp_path / "report.pdf").write_text("second version")

    undo_actions = undo_last_batch(tmp_path)

    assert len(undo_actions) == 1
    assert undo_actions[0].status == "restored"
    assert (tmp_path / "report.pdf").read_text() == "second version"
    assert (tmp_path / "report (1).pdf").read_text() == "first version"


def test_cli_organize_and_undo_end_to_end(tmp_path: Path) -> None:
    (tmp_path / "archive.zip").write_text("zip data")

    assert main([str(tmp_path), "--dry-run"]) == 0
    assert (tmp_path / "archive.zip").exists()

    assert main([str(tmp_path)]) == 0
    assert (tmp_path / "Archives" / "archive.zip").exists()

    assert main([str(tmp_path), "--undo"]) == 0
    assert (tmp_path / "archive.zip").exists()