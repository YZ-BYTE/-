from app.schemas import AISearchResultItem, PageMeta


def build_curated_score(index: int) -> float:
    return round(max(0.5, 1.0 - index * 0.05), 2)


def build_paged_meta(page: int, limit: int, total: int) -> PageMeta:
    return PageMeta(page=page, limit=limit, total=total)


def build_direct_ai_movie(candidate) -> dict:
    return {
        "id": None,
        "douban_id": None,
        "external_id": None,
        "title": candidate.title,
        "original_title": None,
        "poster_url": None,
        "local_poster_path": None,
        "playback_url": None,
        "playback_platform": None,
        "playback_status": "unavailable",
        "is_playable": False,
        "overview": None,
        "director": candidate.director or None,
        "actors": None,
        "year": candidate.year,
        "douban_rating": None,
        "source": "ai",
        "release_date": None,
        "country": None,
        "language": None,
        "runtime": None,
        "created_at": None,
        "updated_at": None,
    }


def build_result_item(movie, reason: str, index: int) -> AISearchResultItem:
    return AISearchResultItem(
        movie=movie,
        score=build_curated_score(index),
        reason=reason,
    )
