from sqlalchemy.orm import Session

from app.models import Movie, MovieEmbedding
from app.services.embedding_service import EmbeddingService
from app.services.movie_sync import MovieSyncService
from app.services.spider import MovieSpider


class AIRemoteEnrichmentService:
    def __init__(self, db: Session):
        self.db = db
        self.spider = MovieSpider()
        self.movie_sync = MovieSyncService(db)
        self.embedding_service = EmbeddingService()

    def should_enrich(self, result_count: int, limit: int) -> bool:
        return result_count < min(limit, 5)

    def enrich_for_query(
        self,
        search_text: str,
        parsed_query=None,
        max_remote_movies: int = 8,
        max_new_embeddings: int = 3,
    ) -> list[Movie]:
        remote_movies = self.spider.search_remote_movies(search_text, parsed_query=parsed_query, limit=max_remote_movies)
        if not remote_movies:
            return []

        synced_movies: list[Movie] = []
        new_embedding_budget = max_new_embeddings

        for movie_data in remote_movies:
            movie = self.movie_sync.upsert_movie(movie_data)
            synced_movies.append(movie)

            has_embedding = (
                self.db.query(MovieEmbedding)
                .filter(MovieEmbedding.movie_id == movie.id)
                .first()
                is not None
            )
            if has_embedding or new_embedding_budget <= 0 or self.embedding_service.client is None:
                continue

            content = self.embedding_service.build_movie_content(movie)
            embedding, model_name = self.embedding_service.create_embedding(content)
            if self.embedding_service.used_openai:
                self.db.add(
                    MovieEmbedding(
                        movie_id=movie.id,
                        embedding=embedding,
                        content_text=content,
                        model_name=model_name,
                    )
                )
                self.db.commit()
                new_embedding_budget -= 1

        return synced_movies
