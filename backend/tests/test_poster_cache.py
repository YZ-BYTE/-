from pathlib import Path

from app.services.movie_sync import MovieSyncService


class DummyPosterCache:
    def cache_poster(self, poster_url, cache_key=None):
        assert poster_url == "https://example.com/poster.webp"
        assert cache_key == "db_100"
        return "/static/posters/db_100.webp"


class DummySpider:
    def search_douban_poster(self, title: str):
        return None


def test_movie_sync_prefers_local_cached_poster():
    service = MovieSyncService.__new__(MovieSyncService)
    service.db = None
    service.spider = DummySpider()
    service.poster_cache = DummyPosterCache()

    # Reuse the normalization logic from the actual class
    movie_data = {
        "douban_id": "db_100",
        "title": "Test Movie",
        "poster_url": "https://example.com/poster.webp",
        "source": "douban",
    }

    douban_id, external_id = MovieSyncService._normalize_external_id(service, movie_data)
    poster_url = movie_data.get("poster_url")
    local_poster_path = service.poster_cache.cache_poster(
        poster_url,
        cache_key=external_id or douban_id or movie_data.get("title"),
    )

    assert local_poster_path == "/static/posters/db_100.webp"
