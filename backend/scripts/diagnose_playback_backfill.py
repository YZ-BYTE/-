import sqlite3
import sys
import time
from collections import Counter, defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from app.services.playback_finder import OfficialPlaybackFinder


DB_PATH = Path(__file__).resolve().parent.parent / "movie_rating.db"


def diagnose(limit: int = 10) -> dict:
    finder = OfficialPlaybackFinder(timeout=6)
    connection = sqlite3.connect(DB_PATH)
    try:
        rows = connection.execute(
            """
            SELECT title, original_title
            FROM movies
            WHERE playback_url IS NULL OR playback_url = ''
            ORDER BY douban_rating DESC, id ASC
            LIMIT ?
            """,
            (limit,),
        ).fetchall()
    finally:
        connection.close()

    hit_counts = Counter()
    elapsed_by_platform = defaultdict(float)
    misses = 0

    for title, original_title in rows:
        queries = [item.strip() for item in [title, original_title] if item and item.strip()]
        matched = False
        for query in queries:
            for platform, url, params_template, extractor in finder.platforms:
                params = {key: value.format(query=query) for key, value in params_template.items()}
                start = time.perf_counter()
                try:
                    response = finder.headers and __import__("requests").get(url, params=params, headers=finder.headers, timeout=finder.timeout)
                    response.raise_for_status()
                    playback_url = extractor(response.text)
                except Exception:
                    playback_url = None
                elapsed = time.perf_counter() - start
                elapsed_by_platform[platform] += elapsed
                if playback_url:
                    hit_counts[platform] += 1
                    matched = True
                    break
            if matched:
                break
        if not matched:
            misses += 1

    return {
        "sample_size": len(rows),
        "hits": dict(hit_counts),
        "elapsed_seconds": {key: round(value, 2) for key, value in elapsed_by_platform.items()},
        "misses": misses,
    }


if __name__ == "__main__":
    print(diagnose())
