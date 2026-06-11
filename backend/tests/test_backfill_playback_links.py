import sqlite3
from pathlib import Path

from scripts.backfill_playback_links import backfill_playback_links, collect_platform_counts


def test_backfill_playback_links_updates_movies_missing_playback_data(tmp_path: Path):
    db_path = tmp_path / "movie_rating.db"
    connection = sqlite3.connect(db_path)
    try:
        connection.execute(
            """
            CREATE TABLE movies (
                id INTEGER PRIMARY KEY,
                title TEXT NOT NULL,
                original_title TEXT,
                playback_url TEXT,
                playback_platform TEXT,
                playback_status TEXT
            )
            """
        )
        connection.execute(
            """
            INSERT INTO movies (title, original_title, playback_url, playback_platform, playback_status)
            VALUES (?, ?, ?, ?, ?)
            """,
            ("盗梦空间", "Inception", None, None, None),
        )
        connection.execute(
            """
            INSERT INTO movies (title, original_title, playback_url, playback_platform, playback_status)
            VALUES (?, ?, ?, ?, ?)
            """,
            ("肖申克的救赎", None, "https://existing.example.com", "existing", "ready"),
        )
        connection.commit()
    finally:
        connection.close()

    class FakeFinder:
        def find_playback_link(self, title: str, original_title: str | None = None):
            if title == "盗梦空间":
                return {
                    "playback_url": "https://www.bilibili.com/bangumi/play/ss28586",
                    "playback_platform": "bilibili",
                    "playback_status": "ready",
                }
            return None

    result = backfill_playback_links(db_path=db_path, finder=FakeFinder(), limit=10)

    assert result == {"checked": 1, "updated": 1, "unresolved": 0}

    connection = sqlite3.connect(db_path)
    try:
        rows = connection.execute(
            """
            SELECT title, playback_url, playback_platform, playback_status
            FROM movies
            ORDER BY id
            """
        ).fetchall()
    finally:
        connection.close()

    assert rows == [
        ("盗梦空间", "https://www.bilibili.com/bangumi/play/ss28586", "bilibili", "ready"),
        ("肖申克的救赎", "https://existing.example.com", "existing", "ready"),
    ]


def test_collect_platform_counts_groups_ready_movies(tmp_path: Path):
    db_path = tmp_path / "movie_rating.db"
    connection = sqlite3.connect(db_path)
    try:
        connection.execute(
            """
            CREATE TABLE movies (
                id INTEGER PRIMARY KEY,
                title TEXT NOT NULL,
                playback_url TEXT,
                playback_platform TEXT,
                playback_status TEXT
            )
            """
        )
        connection.execute(
            "INSERT INTO movies (title, playback_url, playback_platform, playback_status) VALUES (?, ?, ?, ?)",
            ("A", "https://a", "bilibili", "ready"),
        )
        connection.execute(
            "INSERT INTO movies (title, playback_url, playback_platform, playback_status) VALUES (?, ?, ?, ?)",
            ("B", "https://b", "qq", "ready"),
        )
        connection.execute(
            "INSERT INTO movies (title, playback_url, playback_platform, playback_status) VALUES (?, ?, ?, ?)",
            ("C", "https://c", "bilibili", "ready"),
        )
        connection.commit()
    finally:
        connection.close()

    counts = collect_platform_counts(db_path)

    assert counts == {"bilibili": 2, "qq": 1}
