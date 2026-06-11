import sqlite3
from pathlib import Path

from scripts.import_playback_links import import_playback_links


def test_import_playback_links_updates_matching_movies(tmp_path: Path):
    db_path = tmp_path / "movie_rating.db"
    connection = sqlite3.connect(db_path)
    try:
        connection.execute(
            """
            CREATE TABLE movies (
                id INTEGER PRIMARY KEY,
                title TEXT NOT NULL
            )
            """
        )
        connection.execute("INSERT INTO movies (title) VALUES (?)", ("盗梦空间",))
        connection.commit()
    finally:
        connection.close()

    result = import_playback_links(db_path)

    assert result == {"updated": 1, "missing": 5}

    connection = sqlite3.connect(db_path)
    try:
        row = connection.execute(
            """
            SELECT playback_url, playback_platform, playback_status
            FROM movies
            WHERE title = ?
            """,
            ("盗梦空间",),
        ).fetchone()
    finally:
        connection.close()

    assert row == (
        "https://www.bilibili.com/bangumi/play/ss28586",
        "bilibili",
        "ready",
    )
