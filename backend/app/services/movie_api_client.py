import os
from typing import Optional

import requests

from app.schemas import ParsedQueryResponse


class MovieAPIClient:
    def __init__(self):
        self.tmdb_api_key = os.getenv("TMDB_API_KEY", "").strip()
        self.tmdb_base_url = os.getenv("TMDB_BASE_URL", "https://api.themoviedb.org/3").strip()
        self.tmdb_image_base_url = os.getenv("TMDB_IMAGE_BASE_URL", "https://image.tmdb.org/t/p/w500").strip()
        self.timeout = 8

    @property
    def available(self) -> bool:
        return bool(self.tmdb_api_key)

    def search_movies(self, keyword: str, parsed_query: ParsedQueryResponse | None = None, limit: int = 20) -> list[dict]:
        if not self.available or not keyword:
            return []

        seen_ids: set[str] = set()
        merged: list[dict] = []
        for candidate in self.build_search_keywords(keyword, parsed_query):
            items = self._search_movies_by_keyword(candidate, limit=limit)
            for item in items:
                normalized = self._normalize_movie(item)
                if not normalized:
                    continue
                movie_id = normalized["douban_id"]
                if movie_id in seen_ids:
                    continue
                seen_ids.add(movie_id)
                merged.append(normalized)
                if len(merged) >= limit:
                    return merged[:limit]
            if merged:
                return merged[:limit]
        return merged[:limit]

    def build_search_keywords(self, original_query: str, parsed_query: ParsedQueryResponse | None = None) -> list[str]:
        candidates: list[str] = []
        if parsed_query:
            if parsed_query.rewritten_query:
                candidates.append(parsed_query.rewritten_query.strip())

            combined_parts = parsed_query.genres + parsed_query.mood + parsed_query.themes
            if combined_parts:
                candidates.append(" ".join(combined_parts).strip())

            if parsed_query.genres and parsed_query.mood:
                candidates.append(" ".join(parsed_query.genres + parsed_query.mood).strip())

            candidates.extend(parsed_query.genres)
            candidates.extend(parsed_query.mood)
            candidates.extend(parsed_query.themes)

        candidates.append(original_query.strip())

        deduped: list[str] = []
        seen = set()
        for candidate in candidates:
            normalized = candidate.strip()
            if not normalized or normalized in seen:
                continue
            seen.add(normalized)
            deduped.append(normalized)
        return deduped

    def _search_movies_by_keyword(self, keyword: str, limit: int = 20) -> list[dict]:
        try:
            response = requests.get(
                f"{self.tmdb_base_url}/search/movie",
                params={
                    "api_key": self.tmdb_api_key,
                    "query": keyword,
                    "language": "zh-CN",
                    "include_adult": "false",
                    "page": 1,
                },
                timeout=self.timeout,
            )
            response.raise_for_status()
            return response.json().get("results", [])[:limit]
        except Exception:
            return []

    def _normalize_movie(self, item: dict) -> Optional[dict]:
        movie_id = item.get("id")
        title = item.get("title") or item.get("name")
        if not movie_id or not title:
            return None

        release_date = item.get("release_date") or ""
        year = None
        if len(release_date) >= 4 and release_date[:4].isdigit():
            year = int(release_date[:4])

        poster_path = item.get("poster_path")
        overview = (item.get("overview") or "").strip() or None

        return {
            "douban_id": f"tmdb_{movie_id}",
            "external_id": str(movie_id),
            "title": title,
            "original_title": item.get("original_title") or title,
            "poster_url": f"{self.tmdb_image_base_url}{poster_path}" if poster_path else None,
            "overview": overview,
            "year": year,
            "release_date": release_date or None,
            "douban_rating": round(float(item.get("vote_average") or 0), 1) if item.get("vote_average") else None,
            "source": "tmdb",
        }
