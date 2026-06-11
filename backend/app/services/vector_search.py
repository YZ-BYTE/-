import re

from sqlalchemy.orm import Session

from app.models import Movie, MovieEmbedding
from app.services.ai_helpers import cosine_similarity
from app.services.embedding_service import EmbeddingService


class VectorSearchService:
    GENRE_ALIASES = {
        "爱情": ["爱情", "恋爱", "浪漫", "爱恋", "情侣", "婚姻", "情感"],
        "科幻": ["科幻", "太空", "未来", "机器人", "人工智能", "宇宙"],
        "悬疑": ["悬疑", "推理", "谜案", "谜团", "调查", "反转"],
        "喜剧": ["喜剧", "搞笑", "幽默", "欢乐"],
        "动作": ["动作", "追车", "枪战", "打斗"],
        "犯罪": ["犯罪", "警匪", "黑帮", "案件"],
        "家庭": ["家庭", "亲情", "家人", "成长"],
        "动画": ["动画", "动漫"],
        "战争": ["战争", "战场", "军队"],
        "剧情": ["剧情", "人生", "现实", "成长"],
        "恐怖": ["恐怖", "惊悚", "血腥", "鬼"],
    }

    def __init__(self, db: Session):
        self.db = db
        self.embedding_service = EmbeddingService()
        self.used_openai = False
        self.provider = "local_lexical"
        self.fallback_reason: str | None = None

    def search_movies(
        self,
        query: str,
        candidate_movies: list[Movie],
        top_k: int = 20,
        extra_terms: list[str] | None = None,
    ) -> list[tuple[Movie, float]]:
        self.used_openai = False
        self.provider = "local_lexical"
        self.fallback_reason = None
        if not candidate_movies:
            return []

        if self.embedding_service.client is None:
            self.fallback_reason = "no_embedding_client"
            return self._search_movies_with_lexical_fallback(query, candidate_movies, top_k, extra_terms)

        query_embedding, _ = self.embedding_service.create_embedding(query)
        self.used_openai = self.embedding_service.used_openai
        if not self.used_openai:
            self.fallback_reason = self.embedding_service.fallback_reason or "embedding_request_failed"
            return self._search_movies_with_lexical_fallback(query, candidate_movies, top_k, extra_terms)

        self.provider = "embedding"
        lexical_terms = self._expand_query_terms(query, extra_terms)
        embeddings = {
            item.movie_id: item.embedding
            for item in self.db.query(MovieEmbedding).filter(
                MovieEmbedding.movie_id.in_([movie.id for movie in candidate_movies])
            ).all()
        }
        missing_embedding_ids = {movie.id for movie in candidate_movies if movie.id not in embeddings}
        if missing_embedding_ids:
            self.provider = "hybrid_partial_fallback"
            self.fallback_reason = "missing_movie_embeddings"

        scored: list[tuple[Movie, float]] = []
        for movie in candidate_movies:
            movie_embedding = embeddings.get(movie.id)
            if movie_embedding:
                score = cosine_similarity(query_embedding, movie_embedding)
            else:
                score = self._lexical_similarity(lexical_terms, movie)
            scored.append((movie, score))

        scored.sort(key=lambda item: item[1], reverse=True)
        return scored[:top_k]

    def _search_movies_with_lexical_fallback(
        self,
        query: str,
        candidate_movies: list[Movie],
        top_k: int,
        extra_terms: list[str] | None = None,
    ) -> list[tuple[Movie, float]]:
        query_terms = self._expand_query_terms(query, extra_terms)
        scored: list[tuple[Movie, float]] = []
        for movie in candidate_movies:
            score = self._lexical_similarity(query_terms, movie)
            if score > 0:
                scored.append((movie, score))

        scored.sort(key=lambda item: item[1], reverse=True)
        return scored[:top_k]

    def _expand_query_terms(self, query: str, extra_terms: list[str] | None = None) -> list[str]:
        terms = [query.strip()]
        terms.extend(extra_terms or [])
        for genre, aliases in self.GENRE_ALIASES.items():
            if genre in query or any(genre in term for term in terms):
                terms.extend(aliases)
        granular_terms: list[str] = []
        for term in terms:
            normalized = term.strip()
            if not normalized:
                continue
            granular_terms.append(normalized)
            granular_terms.extend(self._tokenize_text(normalized))

        deduped: list[str] = []
        seen = set()
        for term in granular_terms:
            if term not in seen:
                seen.add(term)
                deduped.append(term)
        return deduped

    @staticmethod
    def _tokenize_text(text: str) -> list[str]:
        fragments = re.split(r"[\s,，。!！?？、/:：;；]+", text)
        return [fragment for fragment in fragments if len(fragment) >= 2]

    @staticmethod
    def _movie_text(movie: Movie) -> str:
        return " ".join(
            part for part in [
                movie.title,
                movie.original_title,
                movie.overview,
                movie.director,
                movie.actors,
                movie.country,
                movie.language,
            ]
            if part
        ).lower()

    def _lexical_similarity(self, query_terms: list[str], movie: Movie) -> float:
        text = self._movie_text(movie)
        if not text:
            return 0.0

        score = 0.0
        matched = 0
        for term in query_terms:
            normalized = term.lower()
            if normalized and normalized in text:
                matched += 1
                score += 1.0 if len(normalized) >= 2 else 0.2

        if matched == 0:
            return 0.0

        quality_bonus = (movie.douban_rating or 0) / 20
        return round(min(1.0, score / max(len(query_terms), 1) + quality_bonus), 4)
