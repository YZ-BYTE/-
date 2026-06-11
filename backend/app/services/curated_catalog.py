from collections.abc import Iterable

from app.models import Movie


def _match_existing_movie(db, movie_data: dict) -> Movie | None:
    title = (movie_data.get("title") or "").strip()
    original_title = (movie_data.get("original_title") or "").strip()
    year = movie_data.get("year")

    if not title:
        return None

    query = db.query(Movie).filter(Movie.title == title)
    if year:
        query = query.filter((Movie.year == year) | (Movie.year.is_(None)))
    movie = query.order_by(Movie.id.asc()).first()
    if movie:
        return movie

    if original_title:
        query = db.query(Movie).filter(Movie.original_title == original_title)
        if year:
            query = query.filter((Movie.year == year) | (Movie.year.is_(None)))
        return query.order_by(Movie.id.asc()).first()

    return None


def upsert_curated_movies(db, curated_movies: Iterable[dict]) -> dict[str, int]:
    created = 0
    updated = 0

    for movie_data in curated_movies:
        existing = _match_existing_movie(db, movie_data)
        payload = {
            "title": movie_data.get("title"),
            "original_title": movie_data.get("original_title"),
            "overview": movie_data.get("overview"),
            "director": movie_data.get("director"),
            "actors": movie_data.get("actors"),
            "year": movie_data.get("year"),
            "douban_rating": movie_data.get("douban_rating"),
            "country": movie_data.get("country"),
            "language": movie_data.get("language"),
            "runtime": movie_data.get("runtime"),
            "release_date": movie_data.get("release_date"),
            "source": movie_data.get("source", "curated"),
        }

        if existing:
            changed = False
            for key, value in payload.items():
                if value not in (None, "") and getattr(existing, key) != value:
                    setattr(existing, key, value)
                    changed = True
            if changed:
                updated += 1
            continue

        db.add(Movie(**payload))
        created += 1

    db.commit()
    return {"created": created, "updated": updated}
