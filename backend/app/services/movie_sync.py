from typing import Any
from sqlalchemy.orm import Session
from app.models import Movie
from app.services.poster_cache import PosterCacheService
from app.services.spider import MovieSpider


class MovieSyncService:
    def __init__(self, db: Session):
        self.db = db
        self.spider = MovieSpider()
        self.poster_cache = PosterCacheService()

    def _normalize_external_id(self, movie_data: dict[str, Any]) -> tuple[str | None, str | None]:
        source = movie_data.get("source") or "douban"
        if source == "maoyan":
            raw_id = movie_data.get("maoyan_id")
            external_id = str(raw_id) if raw_id is not None else None
            douban_id = f"maoyan_{external_id}" if external_id else None
        else:
            raw_id = movie_data.get("douban_id") or movie_data.get("maoyan_id")
            external_id = str(raw_id) if raw_id is not None else None
            douban_id = external_id
        return douban_id, external_id

    def upsert_movie(self, movie_data: dict[str, Any]) -> Movie:
        douban_id, external_id = self._normalize_external_id(movie_data)
        movie = None
        if douban_id:
            movie = self.db.query(Movie).filter(Movie.douban_id == douban_id).first()

        poster_url = movie_data.get("poster_url")
        if not poster_url:
            poster_url = self.spider.search_douban_poster(movie_data.get("title", ""))
        local_poster_path = self.poster_cache.cache_poster(
            poster_url,
            cache_key=external_id or douban_id or movie_data.get("title"),
        )

        payload = {
            "douban_id": douban_id,
            "external_id": external_id,
            "source": movie_data.get("source"),
            "title": movie_data.get("title"),
            "original_title": movie_data.get("original_title"),
            "poster_url": poster_url,
            "local_poster_path": local_poster_path,
            "overview": movie_data.get("overview"),
            "director": movie_data.get("director"),
            "actors": movie_data.get("actors"),
            "year": movie_data.get("year"),
            "release_date": movie_data.get("release_date"),
            "country": movie_data.get("country"),
            "language": movie_data.get("language"),
            "runtime": movie_data.get("runtime"),
            "douban_rating": movie_data.get("douban_rating"),
        }

        if movie:
            for key, value in payload.items():
                if value is not None and value != "":
                    setattr(movie, key, value)
        else:
            movie = Movie(**payload)
            self.db.add(movie)

        self.db.commit()
        self.db.refresh(movie)
        return movie
