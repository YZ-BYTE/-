import os

import requests

from app.models import Movie
from app.services.ai_helpers import (
    DEFAULT_EMBEDDING_BASE_URL,
    DEFAULT_EMBEDDING_MODEL,
    DEFAULT_EMBEDDING_PATH,
    deterministic_embedding,
    get_embedding_client,
)


class EmbeddingService:
    def __init__(self):
        self.client = get_embedding_client()
        self.model_name = DEFAULT_EMBEDDING_MODEL
        self.base_url = DEFAULT_EMBEDDING_BASE_URL
        self.path = DEFAULT_EMBEDDING_PATH
        self.used_openai = False
        self.fallback_reason: str | None = None

    @staticmethod
    def build_movie_content(movie: Movie) -> str:
        parts = [
            f"标题：{movie.title}",
            f"原始标题：{movie.original_title}" if movie.original_title else None,
            f"导演：{movie.director}" if movie.director else None,
            f"演员：{movie.actors}" if movie.actors else None,
            f"地区：{movie.country}" if movie.country else None,
            f"语言：{movie.language}" if movie.language else None,
            f"上映年份：{movie.year}" if movie.year else None,
            f"时长：{movie.runtime} 分钟" if movie.runtime else None,
            f"评分：{movie.douban_rating}" if movie.douban_rating else None,
            f"简介：{movie.overview}" if movie.overview else None,
        ]
        return "\n".join(part for part in parts if part)

    def create_embedding(self, text: str) -> tuple[list[float], str]:
        api_key = os.getenv("OPENAI_API_KEY")
        if self.path == "/embeddings/multimodal" and self.base_url and api_key:
            return self._create_multimodal_embedding(text, api_key)

        if not self.client:
            self.used_openai = False
            self.fallback_reason = "no_embedding_client"
            return deterministic_embedding(text), "local-fallback-hash"

        try:
            response = self.client.embeddings.create(
                model=self.model_name,
                input=text,
                timeout=20,
            )
            self.used_openai = True
            self.fallback_reason = None
            embedding = response.data[0].embedding
            return embedding, self.model_name
        except Exception as exc:
            self.used_openai = False
            message = str(exc)
            if "InvalidSubscription" in message:
                self.fallback_reason = "embedding_subscription_required"
            else:
                self.fallback_reason = "embedding_request_failed"
            return deterministic_embedding(text), "local-fallback-hash"

    def _create_multimodal_embedding(self, text: str, api_key: str) -> tuple[list[float], str]:
        url = self.base_url.rstrip("/") + self.path
        payload = {
            "model": self.model_name,
            "input": [
                {
                    "type": "text",
                    "text": text,
                }
            ],
        }
        headers = {
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
        }
        try:
            response = requests.post(url, headers=headers, json=payload, timeout=20)
            response.raise_for_status()
            body = response.json()
            embedding = body["data"]["embedding"]
            self.used_openai = True
            self.fallback_reason = None
            return embedding, self.model_name
        except requests.HTTPError as exc:
            self.used_openai = False
            message = exc.response.text if exc.response is not None else str(exc)
            if "InvalidSubscription" in message:
                self.fallback_reason = "embedding_subscription_required"
            else:
                self.fallback_reason = "embedding_request_failed"
            return deterministic_embedding(text), "local-fallback-hash"
        except Exception:
            self.used_openai = False
            self.fallback_reason = "embedding_request_failed"
            return deterministic_embedding(text), "local-fallback-hash"
