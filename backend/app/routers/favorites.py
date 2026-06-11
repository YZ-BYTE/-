from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session, joinedload
from app.database import get_db
from app.models import Favorite, Movie, User
from app.schemas import ApiResponse, FavoriteResponse, FavoriteStatusResponse, PageMeta, PageResponse
from app.utils.security import get_current_user

router = APIRouter(prefix="/api/favorites", tags=["收藏"])


@router.post("/{movie_id}", response_model=ApiResponse)
def create_favorite(
    movie_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    movie = db.query(Movie).filter(Movie.id == movie_id).first()
    if not movie:
        raise HTTPException(status_code=404, detail="电影不存在")

    existing = db.query(Favorite).filter(
        Favorite.user_id == current_user.id,
        Favorite.movie_id == movie_id,
    ).first()
    if existing:
        return ApiResponse(message="已收藏", data={"movie_id": movie_id, "favorited": True})

    favorite = Favorite(user_id=current_user.id, movie_id=movie_id)
    db.add(favorite)
    db.commit()
    return ApiResponse(message="收藏成功", data={"movie_id": movie_id, "favorited": True})


@router.delete("/{movie_id}", response_model=ApiResponse)
def delete_favorite(
    movie_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    favorite = db.query(Favorite).filter(
        Favorite.user_id == current_user.id,
        Favorite.movie_id == movie_id,
    ).first()
    if favorite:
        db.delete(favorite)
        db.commit()
    return ApiResponse(message="已取消收藏", data={"movie_id": movie_id, "favorited": False})


@router.get("", response_model=ApiResponse)
def get_favorites(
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


@router.get("/{movie_id}/status", response_model=ApiResponse)
def get_favorite_status(
    movie_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    favorited = db.query(Favorite).filter(
        Favorite.user_id == current_user.id,
        Favorite.movie_id == movie_id,
    ).first() is not None
    data = FavoriteStatusResponse(movie_id=movie_id, favorited=favorited)
    return ApiResponse(data=data.model_dump())
