from sqlalchemy import desc
from sqlalchemy.orm import Session

from app.models import Favorite, Movie, MovieSimilarity, Rating, RecommendationLog, User, WatchHistory
from app.schemas import ParsedQueryResponse
from app.services.ai_query_parser import AIQueryParser
from app.services.ranking import RankingService
from app.services.reason_generator import ReasonGenerator
from app.services.user_profile import UserProfileService
from app.services.vector_search import VectorSearchService


class RecommendationService:
    def __init__(self, db: Session):
        self.db = db
        self.vector_search = VectorSearchService(db)
        self.parser = AIQueryParser()
        self.reason_generator = ReasonGenerator()
        self.user_profile_service = UserProfileService(db)

    def get_for_user(self, user: User | None, limit: int = 8):
        scene = "home_for_you"
        if not user:
            movies = (
                self.db.query(Movie)
                .order_by(desc(Movie.douban_rating), desc(Movie.created_at))
                .limit(limit)
                .all()
            )
            return [
                {
                    "movie": movie,
                    "score": RankingService.compute_quality_score(movie),
                    "reason": "当前基于全站高分与热门程度进行推荐。",
                }
                for movie in movies
            ], scene

        profile = self.user_profile_service.get_or_build_profile(user)
        query = " ".join(profile.top_genres_json or []) or "高分电影推荐"
        candidates = self.db.query(Movie).order_by(desc(Movie.douban_rating), desc(Movie.created_at)).limit(60).all()
        scored = self.vector_search.search_movies(query, candidates, top_k=limit)
        items = [
            {
                "movie": movie,
                "score": score,
                "reason": self.reason_generator.generate_reason(
                    movie,
                    ParsedQueryResponse(genres=profile.top_genres_json or [], confidence=0.6),
                    profile.preference_summary or "",
                ),
            }
            for movie, score in scored
        ]
        self._log_recommendations(user.id, scene, None, query, items)
        return items, scene

    def get_similar_movies(self, movie_id: int, limit: int = 8):
        cached = (
            self.db.query(MovieSimilarity)
            .filter(MovieSimilarity.movie_id == movie_id)
            .order_by(desc(MovieSimilarity.score))
            .limit(limit)
            .all()
        )
        if cached:
            items = []
            for row in cached:
                movie = self.db.query(Movie).filter(Movie.id == row.similar_movie_id).first()
                if not movie:
                    continue
                items.append(
                    {
                        "movie": movie,
                        "score": row.score,
                        "reason": "题材、剧情摘要和整体风格相近。",
                    }
                )
            return items

        current_movie = self.db.query(Movie).filter(Movie.id == movie_id).first()
        if not current_movie:
            return []
        candidates = self.db.query(Movie).filter(Movie.id != movie_id).order_by(desc(Movie.douban_rating)).limit(80).all()
        query = " ".join(filter(None, [current_movie.title, current_movie.overview or ""]))
        scored = self.vector_search.search_movies(query, candidates, top_k=limit)
        items = [
            {
                "movie": movie,
                "score": score,
                "reason": "题材、叙事关注点和内容描述与当前影片接近。",
            }
            for movie, score in scored
        ]
        return items

    def recompute_similarities(self, top_k: int = 20) -> int:
        self.db.query(MovieSimilarity).delete()
        self.db.commit()

        movies = self.db.query(Movie).order_by(desc(Movie.douban_rating), desc(Movie.created_at)).limit(200).all()
        created = 0
        for movie in movies:
            candidates = [candidate for candidate in movies if candidate.id != movie.id]
            scored = self.vector_search.search_movies(movie.title + " " + (movie.overview or ""), candidates, top_k=top_k)
            for similar_movie, score in scored:
                self.db.add(
                    MovieSimilarity(
                        movie_id=movie.id,
                        similar_movie_id=similar_movie.id,
                        score=score,
                        source="embedding_fallback",
                    )
                )
                created += 1
        self.db.commit()
        return created

    def _log_recommendations(self, user_id: int | None, scene: str, source_movie_id: int | None, query: str, items: list[dict]):
        log = RecommendationLog(
            user_id=user_id,
            scene=scene,
            source_movie_id=source_movie_id,
            request_context_json={"query": query},
            recommended_movie_ids_json=[item["movie"].id for item in items],
        )
        self.db.add(log)
        self.db.commit()
