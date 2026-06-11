import argparse
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.database import SessionLocal
from app.models import Movie, MovieEmbedding
from app.services.embedding_service import EmbeddingService


def main():
    parser = argparse.ArgumentParser(description="Build movie embeddings")
    parser.add_argument("--limit", type=int, default=200)
    parser.add_argument("--all", action="store_true")
    args = parser.parse_args()

    db = SessionLocal()
    embedding_service = EmbeddingService()
    try:
        query = (
            db.query(Movie)
            .outerjoin(MovieEmbedding, MovieEmbedding.movie_id == Movie.id)
            .filter(MovieEmbedding.id.is_(None))
            .order_by(Movie.created_at.desc())
        )
        if not args.all:
            query = query.limit(args.limit)
        movies = query.all()

        created = 0
        for movie in movies:
            content = embedding_service.build_movie_content(movie)
            embedding, model_name = embedding_service.create_embedding(content)
            db.add(
                MovieEmbedding(
                    movie_id=movie.id,
                    embedding=embedding,
                    content_text=content,
                    model_name=model_name,
                )
            )
            created += 1
        db.commit()
        print(f"movie_embeddings: created {created}")
    finally:
        db.close()


if __name__ == "__main__":
    main()
