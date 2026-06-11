import time

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import SearchLog, User
from app.schemas import AIQuerySearchRequest, AIQuerySearchResponse, ApiResponse
from app.services.ai_curated_search import AICuratedSearchService
from app.services.ai_search_response_builder import build_direct_ai_movie, build_paged_meta, build_result_item
from app.utils.security import get_optional_current_user

router = APIRouter(prefix="/api/ai", tags=["AI 搜索"])


@router.post("/search", response_model=ApiResponse)
def ai_search(
    payload: AIQuerySearchRequest,
    db: Session = Depends(get_db),
    current_user: User | None = Depends(get_optional_current_user),
):
    started_at = time.perf_counter()
    curated_service = AICuratedSearchService(db)

    parse_started_at = time.perf_counter()
    parsed = curated_service.summarize_query(payload.query)
    print(
        f"AI_SEARCH_DEBUG stage=parse elapsed_ms={int((time.perf_counter() - parse_started_at) * 1000)} "
        f"query={payload.query!r}",
        flush=True,
    )

    curate_started_at = time.perf_counter()
    candidates, openai_used, curate_error = curated_service.curate_movies(payload.query)
    print(
        f"AI_SEARCH_DEBUG stage=curate elapsed_ms={int((time.perf_counter() - curate_started_at) * 1000)} "
        f"candidate_count={len(candidates)} openai_used={openai_used} curate_error={curate_error!r}",
        flush=True,
    )

    resolved_items = []
    remote_backfill_used = False
    direct_ai_used = False
    resolve_started_at = time.perf_counter()
    for candidate in candidates:
        movie, used_remote = curated_service.resolve_candidate(candidate)
        remote_backfill_used = remote_backfill_used or used_remote
        direct_ai_used = direct_ai_used or movie is None
        resolved_items.append(
            {
                "movie": movie if movie else build_direct_ai_movie(candidate),
                "reason": candidate.reason,
            }
        )
    print(
        f"AI_SEARCH_DEBUG stage=resolve elapsed_ms={int((time.perf_counter() - resolve_started_at) * 1000)} "
        f"resolved_count={len(resolved_items)} remote_backfill_used={remote_backfill_used}",
        flush=True,
    )

    total = len(resolved_items)
    offset = (payload.page - 1) * payload.limit
    paged_items = resolved_items[offset:offset + payload.limit]

    latency_ms = int((time.perf_counter() - started_at) * 1000)
    search_log = SearchLog(
        user_id=current_user.id if current_user else None,
        query_text=payload.query,
        parsed_query_json=parsed.model_dump(),
        result_count=total,
        query_embedding=None,
        latency_ms=latency_ms,
    )
    db.add(search_log)
    db.commit()
    print(
        f"AI_SEARCH_DEBUG stage=complete elapsed_ms={latency_ms} total={total} "
        f"retrieval_provider={'ai_curated_unavailable' if curate_error else ('ai_curated_direct' if direct_ai_used else ('ai_curated_remote_backfill' if remote_backfill_used else 'ai_curated'))}",
        flush=True,
    )

    retrieval_provider = "ai_curated"
    retrieval_fallback_reason = curate_error
    if curate_error:
        retrieval_provider = "ai_curated_unavailable"
    elif direct_ai_used:
        retrieval_provider = "ai_curated_direct"
    elif remote_backfill_used:
        retrieval_provider = "ai_curated_remote_backfill"

    response = AIQuerySearchResponse(
        query=payload.query,
        parsed_query=parsed,
        query_rewrite="",
        query_summary=parsed.understanding_summary,
        results=[
            build_result_item(item["movie"], item["reason"], index)
            for index, item in enumerate(paged_items)
        ],
        meta=build_paged_meta(payload.page, payload.limit, total),
        openai_used=openai_used,
        parsing_provider="doubao" if openai_used else "local_rules",
        retrieval_provider=retrieval_provider,
        retrieval_fallback_reason=retrieval_fallback_reason,
    )
    return ApiResponse(data=response.model_dump())
