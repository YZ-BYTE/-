import threading
from datetime import date
from sqlalchemy import desc
from sqlalchemy.orm import Session
from app.database import SessionLocal
from app.models import Movie
from app.services.movie_sync import MovieSyncService
from app.services.spider import MovieSpider


class CatalogService:
    _poster_cache_lock = threading.Lock()
    _pending_poster_movie_ids: set[int] = set()

    def __init__(self, db: Session):
        self.db = db
        self.spider = MovieSpider()
        self.sync_service = MovieSyncService(db)

    @staticmethod
    def _needs_local_poster(movie: Movie) -> bool:
        return bool(movie.id and not movie.local_poster_path)

    @classmethod
    def schedule_poster_cache(cls, movie_ids: list[int]) -> int:
        normalized_ids = sorted({movie_id for movie_id in movie_ids if movie_id})
        if not normalized_ids:
            return 0

        with cls._poster_cache_lock:
            pending_ids = [movie_id for movie_id in normalized_ids if movie_id not in cls._pending_poster_movie_ids]
            if not pending_ids:
                return 0
            cls._pending_poster_movie_ids.update(pending_ids)

        threading.Thread(target=cls._cache_posters_worker, args=(pending_ids,), daemon=True).start()
        return len(pending_ids)

    @classmethod
    def _cache_posters_worker(cls, movie_ids: list[int]) -> None:
        db = SessionLocal()
        try:
            cls(db).cache_posters_for_movie_ids(movie_ids)
        finally:
            db.close()
            with cls._poster_cache_lock:
                for movie_id in movie_ids:
                    cls._pending_poster_movie_ids.discard(movie_id)

    def schedule_poster_cache_for_movies(self, movies: list[Movie]) -> int:
        return self.schedule_poster_cache([movie.id for movie in movies if self._needs_local_poster(movie)])

    def cache_posters_for_movie_ids(self, movie_ids: list[int]) -> int:
        normalized_ids = sorted({movie_id for movie_id in movie_ids if movie_id})
        if not normalized_ids:
            return 0

        movies = (
            self.db.query(Movie)
            .filter(Movie.id.in_(normalized_ids))
            .order_by(desc(Movie.douban_rating), desc(Movie.created_at))
            .all()
        )

        updated = 0
        for movie in movies:
            if movie.local_poster_path:
                continue

            poster_url = movie.poster_url or self.spider.search_douban_poster(movie.title)
            if poster_url and not movie.poster_url:
                movie.poster_url = poster_url

            if not movie.poster_url:
                continue

            local_path = self.sync_service.poster_cache.cache_poster(
                movie.poster_url,
                cache_key=movie.external_id or movie.douban_id or movie.title,
            )
            if local_path:
                movie.local_poster_path = local_path
                updated += 1

        if updated:
            self.db.commit()
        return updated

    def sync_now_playing(self) -> int:
        movies_data = self.spider.get_maoyan_now_playing()
        count = 0
        for movie_data in movies_data:
            self.sync_service.upsert_movie(movie_data)
            count += 1
        return count

    def sync_coming_soon(self) -> int:
        movies_data = self.spider.get_maoyan_coming_soon()
        count = 0
        for movie_data in movies_data:
            self.sync_service.upsert_movie(movie_data)
            count += 1
        return count

    def sync_top_movies(self, pages: int = 1) -> int:
        count = 0
        imported_pages = 0
        for start in range(0, 250, 25):
            if imported_pages >= max(pages, 1):
                break

            movies_data = self.spider.get_douban_top250(start=start, limit=25)
            if not movies_data:
                break

            page_ids = [str(movie.get("douban_id")) for movie in movies_data if movie.get("douban_id")]
            if page_ids:
                existing_ids = {
                    movie_id
                    for (movie_id,) in self.db.query(Movie.douban_id).filter(Movie.douban_id.in_(page_ids)).all()
                }
                if len(existing_ids) == len(page_ids):
                    continue

            for movie_data in movies_data:
                self.sync_service.upsert_movie(movie_data)
                count += 1
            imported_pages += 1
        return count

    def backfill_missing_posters(self, limit: int = 30) -> int:
        movies = (
            self.db.query(Movie)
            .filter(
                ((Movie.poster_url.is_(None)) | (Movie.poster_url == ""))
                | ((Movie.local_poster_path.is_(None)) | (Movie.local_poster_path == ""))
            )
            .order_by(desc(Movie.douban_rating), desc(Movie.created_at))
            .limit(limit)
            .all()
        )

        updated = 0
        for movie in movies:
            poster_url = self.spider.search_douban_poster(movie.title)
            if poster_url and not movie.poster_url:
                movie.poster_url = poster_url
            if movie.poster_url and not movie.local_poster_path:
                movie.local_poster_path = self.sync_service.poster_cache.cache_poster(
                    movie.poster_url,
                    cache_key=movie.external_id or movie.douban_id or movie.title,
                )
            if movie.poster_url or movie.local_poster_path:
                updated += 1

        if updated:
            self.db.commit()
        return updated

    def cache_all_posters(self, batch_size: int = 200) -> dict:
        movies = (
            self.db.query(Movie)
            .filter(Movie.poster_url.isnot(None), Movie.poster_url != "")
            .order_by(desc(Movie.douban_rating), desc(Movie.created_at))
            .all()
        )

        scanned = 0
        cached = 0
        skipped = 0

        for movie in movies:
            scanned += 1
            if movie.local_poster_path:
                skipped += 1
                continue

            local_path = self.sync_service.poster_cache.cache_poster(
                movie.poster_url,
                cache_key=movie.external_id or movie.douban_id or movie.title,
            )
            if local_path:
                movie.local_poster_path = local_path
                cached += 1

            if scanned % batch_size == 0:
                self.db.commit()

        if scanned:
            self.db.commit()

        return {
            "scanned": scanned,
            "cached": cached,
            "skipped": skipped,
        }

    def preload_catalog(self) -> dict:
        return {
            "now_playing": self.sync_now_playing(),
            "coming_soon": self.sync_coming_soon(),
            "top_movies": self.sync_top_movies(pages=2),
            "posters_filled": self.backfill_missing_posters(limit=50),
            "date": str(date.today()),
        }
