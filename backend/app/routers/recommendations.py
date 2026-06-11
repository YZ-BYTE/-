from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Movie, User
from app.schemas import ApiResponse, RecommendationItemResponse, RecommendationListResponse
from app.services.recommendation import RecommendationService
from app.utils.security import get_optional_current_user

router = APIRouter(prefix="/api/recommendations", tags=["推荐"])


@router.get("/for-you", response_model=ApiResponse)
def get_for_you_recommendations(
    limit: int = Query(8, ge=1, le=20),
    db: Session = Depends(get_db),
    current_user: User | None = Depends(get_optional_current_user),
):
    service = RecommendationService(db)
    items, scene = service.get_for_user(current_user, limit=limit)
    payload = RecommendationListResponse(
        scene=scene,
        items=[
            RecommendationItemResponse(movie=item["movie"], score=item["score"], reason=item["reason"])
            for item in items
        ],
    )
    return ApiResponse(data=payload.model_dump())


@router.get("/similar/{movie_id}", response_model=ApiResponse)
def get_similar_movies(movie_id: int, limit: int = Query(8, ge=1, le=20), db: Session = Depends(get_db)):
    movie = db.query(Movie).filter(Movie.id == movie_id).first()
    if not movie:
        raise HTTPException(status_code=404, detail="电影不存在")

    service = RecommendationService(db)
    items = service.get_similar_movies(movie_id, limit=limit)
    payload = RecommendationListResponse(
        scene="movie_similar",
        items=[
            RecommendationItemResponse(movie=item["movie"], score=item["score"], reason=item["reason"])
            for item in items
        ],
    )
    return ApiResponse(data=payload.model_dump())
