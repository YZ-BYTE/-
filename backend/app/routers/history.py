from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session, joinedload
from app.database import get_db
from app.models import Movie, User, WatchHistory
from app.schemas import ApiResponse, HistoryCreate, PageMeta, PageResponse, SearchHistoryCreate, WatchHistoryResponse
from app.utils.security import get_current_user

router = APIRouter(prefix="/api/history", tags=["历史"])


def _create_history_record(movie_id: int, action_type: str, current_user: User, db: Session) -> ApiResponse:
    movie = db.query(Movie).filter(Movie.id == movie_id).first()
    if not movie:
        raise HTTPException(status_code=404, detail="电影不存在")

    history = WatchHistory(user_id=current_user.id, movie_id=movie_id, action_type=action_type)
    db.add(history)
    db.commit()
    db.refresh(history)
    return ApiResponse(
        message="记录成功",
        data=WatchHistoryResponse.model_validate(history).model_dump(),
    )


@router.post("/view", response_model=ApiResponse)
def create_view_history(
    payload: HistoryCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return _create_history_record(payload.movie_id, "view_detail", current_user, db)


@router.post("/search", response_model=ApiResponse)
def create_search_history(
    payload: SearchHistoryCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return _create_history_record(payload.movie_id, "search_click", current_user, db)


@router.get("", response_model=ApiResponse)
def get_history(
    page: int = Query(1, ge=1),
    limit: int = Query(20, ge=1, le=100),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    base_query = db.query(WatchHistory).options(joinedload(WatchHistory.movie)).filter(
        WatchHistory.user_id == current_user.id
    )
    total = base_query.count()
    items = base_query.order_by(WatchHistory.created_at.desc()).offset((page - 1) * limit).limit(limit).all()
    data = PageResponse(
        items=[WatchHistoryResponse.model_validate(item).model_dump() for item in items],
        meta=PageMeta(page=page, limit=limit, total=total),
    )
    return ApiResponse(data=data.model_dump())
