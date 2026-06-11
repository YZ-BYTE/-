from typing import List
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session, joinedload
from app.database import get_db
from app.models import Favorite, Rating, User, WatchHistory
from app.schemas import (
    ApiResponse,
    FavoriteResponse,
    PageMeta,
    PageResponse,
    RatingWithMovieResponse,
    UserResponse,
    UserProfileResponse,
    UserUpdate,
    WatchHistoryResponse,
)
from app.services.user_profile import UserProfileService
from app.utils.security import get_current_user

router = APIRouter(prefix="/api/users", tags=["用户"])


@router.get("/me", response_model=UserResponse)
def get_current_user_info(current_user: User = Depends(get_current_user)):
    return current_user


@router.put("/me", response_model=UserResponse)
def update_current_user(
    user_update: UserUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    if user_update.username is not None:
        current_user.username = user_update.username
        db.commit()
        db.refresh(current_user)
    return current_user


@router.get("/ratings", response_model=List[RatingWithMovieResponse])
def get_user_ratings(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    return (
        db.query(Rating)
        .options(joinedload(Rating.movie))
        .filter(Rating.user_id == current_user.id)
        .order_by(Rating.updated_at.desc())
        .all()
    )


@router.get("/favorites", response_model=ApiResponse)
def get_user_favorites(
    page: int = Query(1, ge=1),
    limit: int = Query(20, ge=1, le=100),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    base_query = db.query(Favorite).options(joinedload(Favorite.movie)).filter(Favorite.user_id == current_user.id)
    total = base_query.count()
    items = base_query.order_by(Favorite.created_at.desc()).offset((page - 1) * limit).limit(limit).all()
    data = PageResponse(
        items=[FavoriteResponse.model_validate(item).model_dump() for item in items],
        meta=PageMeta(page=page, limit=limit, total=total),
    )
    return ApiResponse(data=data.model_dump())


@router.get("/history", response_model=ApiResponse)
def get_user_history(
    page: int = Query(1, ge=1),
    limit: int = Query(20, ge=1, le=100),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    base_query = (
        db.query(WatchHistory)
        .options(joinedload(WatchHistory.movie))
        .filter(WatchHistory.user_id == current_user.id)
    )
    total = base_query.count()
    items = base_query.order_by(WatchHistory.created_at.desc()).offset((page - 1) * limit).limit(limit).all()
    data = PageResponse(
        items=[WatchHistoryResponse.model_validate(item).model_dump() for item in items],
        meta=PageMeta(page=page, limit=limit, total=total),
    )
    return ApiResponse(data=data.model_dump())


@router.get("/profile-preferences", response_model=ApiResponse)
def get_user_profile_preferences(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    profile = UserProfileService(db).get_or_build_profile(current_user)
    data = UserProfileResponse(
        top_genres=profile.top_genres_json or [],
        top_countries=profile.top_countries_json or [],
        preferred_year_range=profile.preferred_year_range or {},
        preferred_runtime_range=profile.preferred_runtime_range or {},
        preference_summary=profile.preference_summary or "",
        updated_at=profile.updated_at,
    )
    return ApiResponse(data=data.model_dump())
