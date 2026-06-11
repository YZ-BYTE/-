from datetime import date, datetime
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import desc, or_
from sqlalchemy.orm import Session
from app.database import get_db
from app.models import Movie, Rating, User
from app.schemas import ApiResponse, MovieResponse, PageMeta, PageResponse, RatingCreate, RatingResponse
from app.services.catalog import CatalogService
from app.services.movie_sync import MovieSyncService
from app.services.spider import MovieSpider
from app.utils.security import get_current_user

router = APIRouter(prefix="/api/movies", tags=["电影"])


def _fetch_and_sync_movies(loader, db: Session) -> list[Movie]:
    service = MovieSyncService(db)
    movies_data = loader() or []
    result = []
    for movie_data in movies_data:
        poster_url = movie_data.get("poster_url")
        if poster_url and ".webp" in poster_url:
            movie_data["poster_url"] = poster_url.replace(".webp", ".jpg")
        movie = service.upsert_movie(movie_data)
        result.append(movie)
    return result


def _parse_release_date(value: Optional[str]) -> Optional[date]:
    if not value:
        return None

    text = value.strip()
    for fmt in ("%Y-%m-%d", "%Y/%m/%d", "%Y.%m.%d"):
        try:
            return datetime.strptime(text, fmt).date()
        except ValueError:
            continue
    return None


def _filter_future_release_movies(movies: list[Movie]) -> list[Movie]:
    today = date.today()
    return [movie for movie in movies if (_parse_release_date(movie.release_date) or date.min) > today]


def _filter_released_movies(movies: list[Movie]) -> list[Movie]:
    today = date.today()
    result = []
    for movie in movies:
        release_at = _parse_release_date(movie.release_date)
        if release_at is None or release_at <= today:
            result.append(movie)
    return result


def _build_search_query(db: Session, keyword: str):
    return db.query(Movie).filter(
        or_(
            Movie.title.contains(keyword),
            Movie.original_title.contains(keyword),
            Movie.director.contains(keyword),
            Movie.actors.contains(keyword),
            Movie.overview.contains(keyword),
        )
    )


@router.get("", response_model=PageResponse)
def get_movies(
    page: int = Query(1, ge=1),
    limit: int = Query(20, ge=1, le=100),
    sort_by: str = Query("year", pattern="^(rating|year|created_at)$"),
    db: Session = Depends(get_db),
):
    offset = (page - 1) * limit
    query = db.query(Movie)
    total = query.count()

    if sort_by == "rating":
        items = query.order_by(desc(Movie.douban_rating), desc(Movie.created_at)).offset(offset).limit(limit).all()
    elif sort_by == "created_at":
        items = query.order_by(desc(Movie.created_at)).offset(offset).limit(limit).all()
    else:
        items = query.order_by(desc(Movie.year), desc(Movie.created_at)).offset(offset).limit(limit).all()

    return PageResponse(
        items=[MovieResponse.model_validate(movie).model_dump() for movie in items],
        meta=PageMeta(page=page, limit=limit, total=total),
    )


@router.get("/home", response_model=ApiResponse)
def get_home_sections(db: Session = Depends(get_db)):
    catalog_service = CatalogService(db)
    top_rated = db.query(Movie).filter(Movie.douban_rating.isnot(None)).order_by(desc(Movie.douban_rating)).limit(8).all()
    recently_added = db.query(Movie).order_by(desc(Movie.created_at)).limit(8).all()
    catalog_service.schedule_poster_cache_for_movies(top_rated + recently_added)
    return ApiResponse(
        data={
            "popular_recommendations": [MovieResponse.model_validate(movie).model_dump() for movie in top_rated],
            "recent_high_rated": [MovieResponse.model_validate(movie).model_dump() for movie in recently_added],
        }
    )


@router.get("/now-playing", response_model=list[MovieResponse])
def get_now_playing(page: int = Query(1, ge=1), db: Session = Depends(get_db)):
    cached_now_playing = (
        db.query(Movie)
        .filter(Movie.source == "maoyan")
        .order_by(desc(Movie.created_at))
        .all()
    )
    if not cached_now_playing:
        CatalogService(db).sync_now_playing()
        cached_now_playing = (
            db.query(Movie)
            .filter(Movie.source == "maoyan")
            .order_by(desc(Movie.created_at))
            .all()
        )

    released_now_playing = _filter_released_movies(cached_now_playing)
    if page == 1:
        return released_now_playing[:25]

    released_movies = _filter_released_movies(
        db.query(Movie).order_by(desc(Movie.douban_rating), desc(Movie.created_at)).all()
    )
    offset = (page - 2) * 25
    return released_movies[offset: offset + 25]


@router.get("/coming-soon", response_model=list[MovieResponse])
def get_coming_soon(page: int = Query(1, ge=1), db: Session = Depends(get_db)):
    if page == 1:
        future_movies = _filter_future_release_movies(
            db.query(Movie).filter(Movie.release_date.isnot(None)).order_by(Movie.release_date.asc()).all()
        )
        if future_movies:
            return future_movies[:25]

        CatalogService(db).sync_coming_soon()

    candidates = (
        db.query(Movie)
        .filter(Movie.release_date.isnot(None))
        .order_by(Movie.release_date.asc(), desc(Movie.created_at))
        .all()
    )
    future_movies = _filter_future_release_movies(candidates)
    offset = (page - 1) * 25
    return future_movies[offset: offset + 25]


@router.post("/refresh", response_model=ApiResponse)
def refresh_movies(pages: int = Query(1, ge=1, le=4), db: Session = Depends(get_db)):
    result = CatalogService(db).preload_catalog()
    if pages > 2:
        result["top_movies"] += CatalogService(db).sync_top_movies(pages=pages - 2)
    return ApiResponse(message="刷新成功", data=result)


@router.get("/search", response_model=PageResponse)
def search_movies(
    q: str = Query(..., min_length=1),
    page: int = Query(1, ge=1),
    limit: int = Query(20, ge=1, le=100),
    sort_by: str = Query("rating", pattern="^(rating|year|created_at)$"),
    db: Session = Depends(get_db),
):
    normalized_q = q.strip()
    query = _build_search_query(db, normalized_q)
    total = query.count()

    # If local metadata is too sparse, pull keyword-related results from Douban search
    # and retry against the updated local catalog.
    if page == 1 and total == 0:
        spider = MovieSpider()
        service = MovieSyncService(db)
        remote_movies = spider.search_douban_movies(normalized_q, limit=20)
        for movie_data in remote_movies:
            service.upsert_movie(movie_data)
        query = _build_search_query(db, normalized_q)
        total = query.count()

    offset = (page - 1) * limit

    if sort_by == "year":
        items = query.order_by(desc(Movie.year), desc(Movie.douban_rating)).offset(offset).limit(limit).all()
    elif sort_by == "created_at":
        items = query.order_by(desc(Movie.created_at)).offset(offset).limit(limit).all()
    else:
        items = query.order_by(desc(Movie.douban_rating), desc(Movie.year)).offset(offset).limit(limit).all()

    return PageResponse(
        items=[MovieResponse.model_validate(movie).model_dump() for movie in items],
        meta=PageMeta(page=page, limit=limit, total=total),
    )


@router.get("/{movie_id}", response_model=MovieResponse)
def get_movie(movie_id: int, db: Session = Depends(get_db)):
    movie = db.query(Movie).filter(Movie.id == movie_id).first()
    if movie is None:
        raise HTTPException(status_code=404, detail="电影不存在")
    CatalogService(db).schedule_poster_cache_for_movies([movie])
    return movie


@router.get("/{movie_id}/rating", response_model=Optional[RatingResponse])
def get_user_movie_rating(
    movie_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return (
        db.query(Rating)
        .filter(Rating.user_id == current_user.id, Rating.movie_id == movie_id)
        .first()
    )


@router.post("/{movie_id}/rating", response_model=RatingResponse)
def create_or_update_rating(
    movie_id: int,
    rating_data: RatingCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    movie = db.query(Movie).filter(Movie.id == movie_id).first()
    if not movie:
        raise HTTPException(status_code=404, detail="电影不存在")

    existing_rating = (
        db.query(Rating)
        .filter(Rating.user_id == current_user.id, Rating.movie_id == movie_id)
        .first()
    )
    if existing_rating:
        existing_rating.rating = rating_data.rating
        db.commit()
        db.refresh(existing_rating)
        return existing_rating

    rating = Rating(user_id=current_user.id, movie_id=movie_id, rating=rating_data.rating)
    db.add(rating)
    db.commit()
    db.refresh(rating)
    return rating
