from collections.abc import Iterator
from contextlib import contextmanager
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
import sqlite3
import uuid


@dataclass(frozen=True)
class MoveRecord:
    id: int
    batch_id: str
    source_path: Path
    dest_path: Path
    moved_at: str
    undone: bool


def generate_batch_id() -> str:
    """Create a short unique ID for a single organize run."""
    return uuid.uuid4().hex[:12]


class HistoryStore:
    """SQLite-backed store for tracking file moves and supporting undo."""

    def __init__(self, db_path: Path) -> None:
        self.db_path = db_path
        self._init_db()

    @contextmanager
    def _connection(self) -> Iterator[sqlite3.Connection]:
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        try:
            yield conn
            conn.commit()
        except Exception:
            conn.rollback()
            raise
        finally:
            conn.close()

    def _init_db(self) -> None:
        with self._connection() as conn:
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS move_history (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    batch_id TEXT NOT NULL,
                    source_path TEXT NOT NULL,
                    dest_path TEXT NOT NULL,
                    moved_at TEXT NOT NULL,
                    undone INTEGER NOT NULL DEFAULT 0
                )
                """
            )
            conn.execute(
                "CREATE INDEX IF NOT EXISTS idx_batch_id ON move_history (batch_id)"
            )

    def record_move(self, batch_id: str, source_path: Path, dest_path: Path) -> int:
        """Save a single file move and return its database row ID."""
        timestamp = datetime.now(timezone.utc).isoformat()
        with self._connection() as conn:
            cursor = conn.execute(
                """
                INSERT INTO move_history (batch_id, source_path, dest_path, moved_at, undone)
                VALUES (?, ?, ?, ?, 0)
                """,
                (
                    batch_id,
                    str(source_path.resolve()),
                    str(dest_path.resolve()),
                    timestamp,
                ),
            )
            if cursor.lastrowid is None:
                raise RuntimeError("Failed to retrieve inserted row ID.")
            return cursor.lastrowid

    def get_latest_batch_id(self) -> str | None:
        """Return the most recent batch_id that still has active (non-undone) moves."""
        with self._connection() as conn:
            row = conn.execute(
                """
                SELECT batch_id FROM move_history
                WHERE undone = 0
                ORDER BY id DESC
                LIMIT 1
                """
            ).fetchone()
            return str(row["batch_id"]) if row else None

    def get_batch_moves(self, batch_id: str) -> list[MoveRecord]:
        """Return active moves for a batch in reverse order for safe undo."""
        with self._connection() as conn:
            rows = conn.execute(
                """
                SELECT id, batch_id, source_path, dest_path, moved_at, undone
                FROM move_history
                WHERE batch_id = ? AND undone = 0
                ORDER BY id DESC
                """,
                (batch_id,),
            ).fetchall()

        return [
            MoveRecord(
                id=int(row["id"]),
                batch_id=str(row["batch_id"]),
                source_path=Path(row["source_path"]),
                dest_path=Path(row["dest_path"]),
                moved_at=str(row["moved_at"]),
                undone=bool(row["undone"]),
            )
            for row in rows
        ]

    def mark_undone(self, record_id: int) -> None:
        """Mark a move record as undone after the file is restored."""
        with self._connection() as conn:
            conn.execute(
                "UPDATE move_history SET undone = 1 WHERE id = ?",
                (record_id,),
            )