from concurrent.futures import ThreadPoolExecutor, TimeoutError as FutureTimeoutError
import time
from dataclasses import dataclass

from sqlalchemy import func, or_
from sqlalchemy.orm import Session

from app.models import Movie
from app.schemas import ParsedQueryResponse
from app.services.ai_helpers import DEFAULT_REASONING_MODEL, get_openai_client, load_prompt, safe_json_loads
from app.services.ai_query_parser import AIQueryParser
from app.services.movie_sync import MovieSyncService
from app.services.spider import MovieSpider


CURATED_MOVIE_SEARCH_FALLBACK_PROMPT = """
You are a movie recommendation assistant.
Based on the user's description, recommend 3 to 8 specific movies and return a JSON array only.
Each item must contain title, year, director, and reason.
If the user only provides an actor name, return representative movies involving that actor.
Do not return an empty array just because the query is short or broad if it still clearly names an actor, director, or franchise.
""".strip()


@dataclass
class AICuratedMovieCandidate:
    title: str
    year: int | None = None
    director: str = ""
    reason: str = ""


class AICuratedSearchService:
    def __init__(self, db: Session):
        self.db = db
        self.client = get_openai_client()
        self.model = DEFAULT_REASONING_MODEL
        self.prompt = load_prompt("curated_movie_search.txt", CURATED_MOVIE_SEARCH_FALLBACK_PROMPT)
        self.parser = AIQueryParser()
        self.movie_sync = MovieSyncService(db)
        self.spider = MovieSpider()
        self.request_timeout_seconds = 35

    def curate_movies(self, query: str) -> tuple[list[AICuratedMovieCandidate], bool, str | None]:
        if not self.client:
            print("AI_CURATED_DEBUG no_ai_client", flush=True)
            return [], False, "no_ai_client"

        openai_used = True
        for attempt in range(2):
            executor = ThreadPoolExecutor(max_workers=1)
            future = executor.submit(self._curate_movies_once, query)
            try:
                candidates, _, error = future.result(timeout=self.request_timeout_seconds)
            except FutureTimeoutError:
                future.cancel()
                executor.shutdown(wait=False, cancel_futures=True)
                print(
                    f"AI_CURATED_DEBUG timeout_after_seconds={self.request_timeout_seconds}",
                    flush=True,
                )
                return [], openai_used, "ai_timeout"
            finally:
                if future.done():
                    executor.shutdown(wait=True, cancel_futures=True)
            if candidates or error == "no_ai_client":
                return candidates, openai_used, None if candidates else error
            if attempt == 0:
                print("AI_CURATED_DEBUG retry_after_empty_or_invalid_response", flush=True)
                continue
            return [], openai_used, error

        return [], openai_used, "invalid_ai_response"

    def _curate_movies_once(self, query: str) -> tuple[list[AICuratedMovieCandidate], bool, str | None]:
        try:
            raw_text = self._generate_candidate_payload(query)
            print(f"AI_CURATED_DEBUG raw_response={raw_text!r}", flush=True)
            payload = safe_json_loads(raw_text, None)
            if isinstance(payload, dict):
                if payload.get("title"):
                    payload = [payload]
                else:
                    payload = payload.get("movies") or payload.get("results") or payload.get("data")
            if not isinstance(payload, list):
                print("AI_CURATED_DEBUG parse_failed not_list_json", flush=True)
                return [], True, "invalid_ai_response"

            candidates: list[AICuratedMovieCandidate] = []
            for item in payload[:8]:
                if not isinstance(item, dict):
                    continue
                title = (item.get("title") or "").strip()
                if not title:
                    continue
                year = item.get("year")
                director = (item.get("director") or "").strip()
                reason = (item.get("reason") or "").strip()
                candidates.append(
                    AICuratedMovieCandidate(
                        title=title,
                        year=year if isinstance(year, int) else None,
                        director=director,
                        reason=reason or "Matches the user's described viewing preference.",
                    )
                )

            if not candidates:
                print("AI_CURATED_DEBUG parse_failed no_candidates", flush=True)
                return [], True, "invalid_ai_response"

            print(f"AI_CURATED_DEBUG parsed_candidates={len(candidates)}", flush=True)
            return candidates, True, None
        except Exception as exc:
            print(f"AI_CURATED_DEBUG exception={exc!r}", flush=True)
            return [], True, "invalid_ai_response"

    def _generate_candidate_payload(self, query: str) -> str:
        started_at = time.perf_counter()
        raw_text = self._generate_with_chat_completions(query)
        if raw_text and raw_text != "[]":
            print(
                f"AI_CURATED_DEBUG generate_candidate_payload source=chat_completions "
                f"elapsed_ms={int((time.perf_counter() - started_at) * 1000)} "
                f"text_len={len(raw_text)}",
                flush=True,
            )
            return raw_text

        print("AI_CURATED_DEBUG fallback_to_responses", flush=True)
        raw_text = self._generate_with_responses(query)
        print(
            f"AI_CURATED_DEBUG generate_candidate_payload source=responses "
            f"elapsed_ms={int((time.perf_counter() - started_at) * 1000)} "
            f"text_len={len(raw_text)}",
            flush=True,
        )
        return raw_text

    def _generate_with_responses(self, query: str) -> str:
        started_at = time.perf_counter()
        print("AI_CURATED_DEBUG responses_create_start", flush=True)
        try:
            response = self.client.responses.create(
                model=self.model,
                input=[
                    {"role": "system", "content": [{"type": "input_text", "text": self.prompt}]},
                    {"role": "user", "content": [{"type": "input_text", "text": query}]},
                ],
                temperature=0,
                timeout=35,
            )
            text = (response.output_text or "").strip()
            print(
                f"AI_CURATED_DEBUG responses_create_done elapsed_ms={int((time.perf_counter() - started_at) * 1000)} "
                f"text_len={len(text)}",
                flush=True,
            )
            return text
        except Exception as exc:
            print(
                f"AI_CURATED_DEBUG responses_create_exception elapsed_ms={int((time.perf_counter() - started_at) * 1000)} "
                f"exception={exc!r}",
                flush=True,
            )
            return ""

    def _generate_with_chat_completions(self, query: str) -> str:
        started_at = time.perf_counter()
        print("AI_CURATED_DEBUG chat_completions_start", flush=True)
        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": self.prompt},
                    {"role": "user", "content": query},
                ],
                temperature=0,
                max_tokens=700,
                response_format={"type": "json_object"},
                extra_body={"thinking": {"type": "disabled"}},
                timeout=35,
            )
            content = response.choices[0].message.content if response.choices else ""
            text = (content or "").strip()
            print(
                f"AI_CURATED_DEBUG chat_completions_done elapsed_ms={int((time.perf_counter() - started_at) * 1000)} "
                f"text_len={len(text)}",
                flush=True,
            )
            return text
        except Exception as exc:
            print(
                f"AI_CURATED_DEBUG chat_completions_exception elapsed_ms={int((time.perf_counter() - started_at) * 1000)} "
                f"exception={exc!r}",
                flush=True,
            )
            return ""

    def summarize_query(self, query: str) -> ParsedQueryResponse:
        started_at = time.perf_counter()
        parsed = self.parser.parse(query, use_openai=False)
        if not parsed.understanding_summary:
            parsed.understanding_summary = f"AI selected several movies based on: {query}"
        print(
            f"AI_CURATED_DEBUG summarize_query elapsed_ms={int((time.perf_counter() - started_at) * 1000)} "
            f"used_openai={self.parser.used_openai}",
            flush=True,
        )
        return parsed

    def filter_candidates_by_query_constraints(
        self,
        query: str,
        candidates: list[AICuratedMovieCandidate],
    ) -> list[AICuratedMovieCandidate]:
        return candidates

    def resolve_candidate(self, candidate: AICuratedMovieCandidate) -> tuple[Movie | None, bool]:
        started_at = time.perf_counter()
        local_match = self._match_local_movie(candidate)
        if local_match:
            print(
                f"AI_CURATED_DEBUG resolve_candidate title={candidate.title!r} source=local "
                f"elapsed_ms={int((time.perf_counter() - started_at) * 1000)}",
                flush=True,
            )
            return local_match, False

        remote_match = self._backfill_remote_movie(candidate)
        if remote_match:
            print(
                f"AI_CURATED_DEBUG resolve_candidate title={candidate.title!r} source=remote "
                f"elapsed_ms={int((time.perf_counter() - started_at) * 1000)}",
                flush=True,
            )
            return remote_match, True
        print(
            f"AI_CURATED_DEBUG resolve_candidate title={candidate.title!r} source=none "
            f"elapsed_ms={int((time.perf_counter() - started_at) * 1000)}",
            flush=True,
        )
        return None, False

    def _match_local_movie(self, candidate: AICuratedMovieCandidate) -> Movie | None:
        normalized_title = candidate.title.strip().lower()
        if not normalized_title:
            return None

        exact_candidates = self.db.query(Movie).filter(
            or_(
                func.lower(Movie.title) == normalized_title,
                func.lower(Movie.original_title) == normalized_title,
            )
        ).all()
        resolved = self._filter_candidates(exact_candidates, candidate)
        if resolved:
            return resolved

        fuzzy_candidates = self.db.query(Movie).filter(
            or_(
                func.lower(Movie.title).contains(normalized_title),
                func.lower(Movie.original_title).contains(normalized_title),
            )
        ).all()
        return self._filter_candidates(fuzzy_candidates, candidate)

    def _filter_candidates(self, movies: list[Movie], candidate: AICuratedMovieCandidate) -> Movie | None:
        if not movies:
            return None

        movies.sort(key=lambda movie: ((movie.douban_rating or 0), movie.created_at), reverse=True)
        return movies[0]

    def _backfill_remote_movie(self, candidate: AICuratedMovieCandidate) -> Movie | None:
        started_at = time.perf_counter()
        remote_movies = self.spider.search_remote_movies(candidate.title, limit=8)
        print(
            f"AI_CURATED_DEBUG remote_search title={candidate.title!r} elapsed_ms={int((time.perf_counter() - started_at) * 1000)} "
            f"remote_count={len(remote_movies)}",
            flush=True,
        )
        if not remote_movies:
            return None

        matching_remote = []
        for item in remote_movies:
            item_title = (item.get("title") or "").strip().lower()
            item_original_title = (item.get("original_title") or "").strip().lower()
            candidate_title = candidate.title.strip().lower()
            if candidate_title not in {item_title, item_original_title} and candidate_title not in item_title:
                continue
            matching_remote.append(item)

        selected = (matching_remote or remote_movies)[0]
        if not selected:
            return None
        return self.movie_sync.upsert_movie(selected)
