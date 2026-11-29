from contextlib import contextmanager
from pathlib import Path
import sqlite3
import uuid


def generate_batch_id() -> str:
    return uuid.uuid4().hex[:12]


class HistoryStore:
    def __init__(self, db_path: Path) -> None:
        self.db_path = db_path
        with self._connect() as conn:
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS move_history (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    batch_id TEXT NOT NULL,
                    source_path TEXT NOT NULL,
                    dest_path TEXT NOT NULL,
                    undone INTEGER NOT NULL DEFAULT 0
                )
                """
            )

    @contextmanager
    def _connect(self):
        conn = sqlite3.connect(self.db_path)
        try:
            yield conn
            conn.commit()
        except Exception:
            conn.rollback()
            raise
        finally:
            conn.close()

    def record_move(self, batch_id: str, source: Path, dest: Path) -> None:
        with self._connect() as conn:
            conn.execute(
                "INSERT INTO move_history (batch_id, source_path, dest_path) VALUES (?, ?, ?)",
                (batch_id, str(source.resolve()), str(dest.resolve())),
            )

    def get_latest_batch(self) -> list[tuple[int, Path, Path]]:
        with self._connect() as conn:
            row = conn.execute(
                "SELECT batch_id FROM move_history WHERE undone = 0 ORDER BY id DESC LIMIT 1"
            ).fetchone()
            if not row:
                return []

            rows = conn.execute(
                """
                SELECT id, source_path, dest_path
                FROM move_history
                WHERE batch_id = ? AND undone = 0
                ORDER BY id DESC
                """,
                (row[0],),
            ).fetchall()

        return [(r[0], Path(r[1]), Path(r[2])) for r in rows]

    def mark_undone(self, record_id: int) -> None:
        with self._connect() as conn:
            conn.execute("UPDATE move_history SET undone = 1 WHERE id = ?", (record_id,))

#ALL DONE