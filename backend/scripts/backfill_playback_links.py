import sqlite3
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from app.services.playback_finder import OfficialPlaybackFinder


DB_PATH = Path(__file__).resolve().parent.parent / "movie_rating.db"


def ensure_playback_columns(connection: sqlite3.Connection) -> None:
    existing_columns = {
        row[1] for row in connection.execute("PRAGMA table_info(movies)").fetchall()
    }
    additions = {
        "playback_url": "TEXT",
        "playback_platform": "TEXT",
        "playback_status": "TEXT",
    }
    for column_name, column_type in additions.items():
        if column_name not in existing_columns:
            connection.execute(f"ALTER TABLE movies ADD COLUMN {column_name} {column_type}")


def ensure_candidate_cache_table(connection: sqlite3.Connection) -> None:
    connection.execute(
        """
        CREATE TABLE IF NOT EXISTS playback_candidates (
            movie_id INTEGER PRIMARY KEY,
            playback_url TEXT,
            playback_platform TEXT,
            playback_status TEXT,
            attempts INTEGER DEFAULT 0
        )
        """
    )


def _build_candidate_query(connection: sqlite3.Connection) -> str:
    existing_columns = {
        row[1] for row in connection.execute("PRAGMA table_info(movies)").fetchall()
    }
    order_by = "id ASC"
    if "douban_rating" in existing_columns:
        order_by = "douban_rating DESC, id ASC"

    return f"""
        SELECT id, title, original_title
        FROM movies
        WHERE playback_url IS NULL OR playback_url = ''
        ORDER BY {order_by}
        LIMIT ?
    """


def _load_cached_candidate(connection: sqlite3.Connection, movie_id: int) -> dict | None:
    row = connection.execute(
        """
        SELECT playback_url, playback_platform, playback_status
        FROM playback_candidates
        WHERE movie_id = ?
        """,
        (movie_id,),
    ).fetchone()
    if not row or not row[0]:
        return None
    return {
        "playback_url": row[0],
        "playback_platform": row[1],
        "playback_status": row[2] or "ready",
    }


def _save_cached_candidate(connection: sqlite3.Connection, movie_id: int, playback_data: dict | None, attempts: int) -> None:
    connection.execute(
        """
        INSERT INTO playback_candidates (movie_id, playback_url, playback_platform, playback_status, attempts)
        VALUES (?, ?, ?, ?, ?)
        ON CONFLICT(movie_id) DO UPDATE SET
            playback_url = excluded.playback_url,
            playback_platform = excluded.playback_platform,
            playback_status = excluded.playback_status,
            attempts = excluded.attempts
        """,
        (
            movie_id,
            playback_data["playback_url"] if playback_data else None,
            playback_data["playback_platform"] if playback_data else None,
            playback_data["playback_status"] if playback_data else None,
            attempts,
        ),
    )


def _retry_find_playback_link(
    finder: OfficialPlaybackFinder,
    title: str,
    original_title: str | None = None,
    retries: int = 2,
) -> tuple[dict | None, int]:
    attempts = 0
    for _ in range(max(1, retries + 1)):
        attempts += 1
        result = finder.find_playback_link(title, original_title)
        if result:
            return result, attempts
    return None, attempts


def backfill_playback_links(
    db_path: Path = DB_PATH,
    finder: OfficialPlaybackFinder | None = None,
    limit: int = 20,
) -> dict[str, int]:
    finder = finder or OfficialPlaybackFinder()
    connection = sqlite3.connect(db_path)
    try:
        ensure_playback_columns(connection)
        ensure_candidate_cache_table(connection)
        rows = connection.execute(_build_candidate_query(connection), (limit,)).fetchall()

        checked = 0
        updated = 0
        unresolved = 0

        for movie_id, title, original_title in rows:
            checked += 1
            playback_data = _load_cached_candidate(connection, movie_id)
            attempts = 0
            if not playback_data:
                playback_data, attempts = _retry_find_playback_link(finder, title, original_title, retries=2)
                _save_cached_candidate(connection, movie_id, playback_data, attempts)

            if not playback_data:
                unresolved += 1
                continue

            connection.execute(
                """
                UPDATE movies
                SET playback_url = ?, playback_platform = ?, playback_status = ?
                WHERE id = ?
                """,
                (
                    playback_data["playback_url"],
                    playback_data["playback_platform"],
                    playback_data["playback_status"],
                    movie_id,
                ),
            )
            updated += 1

        connection.commit()
        return {"checked": checked, "updated": updated, "unresolved": unresolved}
    finally:
        connection.close()


def collect_platform_counts(db_path: Path = DB_PATH) -> dict[str, int]:
    connection = sqlite3.connect(db_path)
    try:
        rows = connection.execute(
            """
            SELECT playback_platform
            FROM movies
            WHERE playback_status = 'ready' AND playback_platform IS NOT NULL AND playback_platform != ''
            """
        ).fetchall()
    finally:
        connection.close()

    counts = Counter(row[0] for row in rows)
    return dict(sorted(counts.items(), key=lambda item: (-item[1], item[0])))


if __name__ == "__main__":
    result = backfill_playback_links(limit=20)
    print(result)
    print(collect_platform_counts())
