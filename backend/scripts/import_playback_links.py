import sqlite3
from pathlib import Path


DB_PATH = Path(__file__).resolve().parent.parent / "movie_rating.db"

PLAYBACK_MAPPINGS = [
    {
        "title": "肖申克的救赎",
        "playback_url": "https://www.bilibili.com/bangumi/play/ep284310?from_spmid=666.7.feed.1&theme=movie",
        "playback_platform": "bilibili",
        "playback_status": "ready",
    },
    {
        "title": "盗梦空间",
        "playback_url": "https://www.bilibili.com/bangumi/play/ss28586",
        "playback_platform": "bilibili",
        "playback_status": "ready",
    },
    {
        "title": "机器人总动员",
        "playback_url": "https://www.bilibili.com/bangumi/play/ep808546?from_spmid=666.7.banner.5",
        "playback_platform": "bilibili",
        "playback_status": "ready",
    },
    {
        "title": "阿甘正传",
        "playback_url": "https://www.bilibili.com/bangumi/play/ss25568/",
        "playback_platform": "bilibili",
        "playback_status": "ready",
    },
    {
        "title": "泰坦尼克号",
        "playback_url": "https://www.bilibili.com/bangumi/play/ep801653?from_spmid=666.7.feed.4&theme=movie",
        "playback_platform": "bilibili",
        "playback_status": "ready",
    },
    {
        "title": "楚门的世界",
        "playback_url": "https://www.bilibili.com/bangumi/play/ep250583?from_spmid=666.7.feed.6&theme=movie",
        "playback_platform": "bilibili",
        "playback_status": "ready",
    },
]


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


def import_playback_links(db_path: Path = DB_PATH) -> dict[str, int]:
    connection = sqlite3.connect(db_path)
    try:
        ensure_playback_columns(connection)
        updated = 0
        missing = 0

        for item in PLAYBACK_MAPPINGS:
            cursor = connection.execute(
                """
                UPDATE movies
                SET playback_url = ?, playback_platform = ?, playback_status = ?
                WHERE title = ?
                """,
                (
                    item["playback_url"],
                    item["playback_platform"],
                    item["playback_status"],
                    item["title"],
                ),
            )
            if cursor.rowcount > 0:
                updated += cursor.rowcount
            else:
                missing += 1

        connection.commit()
        return {"updated": updated, "missing": missing}
    finally:
        connection.close()


if __name__ == "__main__":
    result = import_playback_links()
    print(result)
