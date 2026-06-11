import os
from pathlib import Path

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Movie, MovieEmbedding, SearchLog
from app.schemas import ApiResponse
from app.services.ai_helpers import (
    DEFAULT_BASE_URL,
    DEFAULT_EMBEDDING_BASE_URL,
    DEFAULT_EMBEDDING_MODEL,
    DEFAULT_EMBEDDING_PATH,
    DEFAULT_REASONING_MODEL,
    get_embedding_client,
    get_openai_client,
)
from app.services.embedding_service import EmbeddingService
from app.services.playback_finder import OfficialPlaybackFinder
from app.services.recommendation import RecommendationService
from scripts.backfill_playback_links import backfill_playback_links

router = APIRouter(prefix="/api/admin", tags=["admin"])
PLAYBACK_DB_PATH = Path(__file__).resolve().parents[2] / "movie_rating.db"


@router.post("/embeddings/backfill", response_model=ApiResponse)
def backfill_embeddings(limit: int = Query(100, ge=1, le=1000), db: Session = Depends(get_db)):
    embedding_service = EmbeddingService()
    movies = (
        db.query(Movie)
        .outerjoin(MovieEmbedding, MovieEmbedding.movie_id == Movie.id)
        .filter(MovieEmbedding.id.is_(None))
        .limit(limit)
        .all()
    )

    created = 0
    for movie in movies:
        content = embedding_service.build_movie_content(movie)
        embedding, model_name = embedding_service.create_embedding(content)
        db.add(
            MovieEmbedding(
                movie_id=movie.id,
                embedding=embedding,
                content_text=content,
                model_name=model_name,
            )
        )
        created += 1
    db.commit()
    return ApiResponse(message="embedding backfill completed", data={"created": created})


@router.post("/recommendations/recompute", response_model=ApiResponse)
def recompute_similar_movies(top_k: int = Query(20, ge=1, le=50), db: Session = Depends(get_db)):
    created = RecommendationService(db).recompute_similarities(top_k=top_k)
    return ApiResponse(message="recommendations recomputed", data={"created": created})


@router.get("/ai/logs", response_model=ApiResponse)
def get_ai_logs(limit: int = Query(20, ge=1, le=200), db: Session = Depends(get_db)):
    logs = db.query(SearchLog).order_by(SearchLog.created_at.desc()).limit(limit).all()
    return ApiResponse(
        data=[
            {
                "id": log.id,
                "query_text": log.query_text,
                "result_count": log.result_count,
                "latency_ms": log.latency_ms,
                "created_at": log.created_at.isoformat() if log.created_at else None,
            }
            for log in logs
        ]
    )


@router.get("/ai/status", response_model=ApiResponse)
def get_ai_status(db: Session = Depends(get_db)):
    api_key_present = bool(os.getenv("OPENAI_API_KEY"))
    client = get_openai_client()
    embedding_client = get_embedding_client()
    embedding_count = db.query(MovieEmbedding).count()
    latest_log = db.query(SearchLog).order_by(SearchLog.created_at.desc()).first()

    return ApiResponse(
        data={
            "openai_configured": api_key_present,
            "openai_client_available": client is not None,
            "base_url": os.getenv("OPENAI_BASE_URL", DEFAULT_BASE_URL).strip() or None,
            "embedding_client_available": embedding_client is not None,
            "embedding_base_url": os.getenv("OPENAI_EMBEDDING_BASE_URL", DEFAULT_EMBEDDING_BASE_URL).strip() or None,
            "embedding_path": os.getenv("OPENAI_EMBEDDING_PATH", DEFAULT_EMBEDDING_PATH).strip() or DEFAULT_EMBEDDING_PATH,
            "reasoning_model": os.getenv("OPENAI_REASONING_MODEL", DEFAULT_REASONING_MODEL).strip() or DEFAULT_REASONING_MODEL,
            "embedding_model": os.getenv("OPENAI_EMBEDDING_MODEL", DEFAULT_EMBEDDING_MODEL).strip() or DEFAULT_EMBEDDING_MODEL,
            "embedding_count": embedding_count,
            "latest_search_log": (
                {
                    "query_text": latest_log.query_text,
                    "result_count": latest_log.result_count,
                    "latency_ms": latest_log.latency_ms,
                    "created_at": latest_log.created_at.isoformat() if latest_log.created_at else None,
                }
                if latest_log
                else None
            ),
        }
    )


@router.get("/playback/status", response_model=ApiResponse)
def get_playback_status(db: Session = Depends(get_db)):
    total_movies = db.query(Movie).count()
    ready_movies = db.query(Movie).filter(Movie.playback_status == "ready", Movie.playback_url.isnot(None)).count()
    missing_movies = db.query(Movie).filter((Movie.playback_url.is_(None)) | (Movie.playback_url == "")).count()
    return ApiResponse(
        data={
            "total_movies": total_movies,
            "ready_movies": ready_movies,
            "missing_movies": missing_movies,
        }
    )


@router.post("/playback/backfill", response_model=ApiResponse)
def trigger_playback_backfill(limit: int = Query(20, ge=1, le=200)):
    result = backfill_playback_links(
        db_path=PLAYBACK_DB_PATH,
        finder=OfficialPlaybackFinder(),
        limit=limit,
    )
    return ApiResponse(message="playback backfill completed", data=result)
