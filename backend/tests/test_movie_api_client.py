from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool
from unittest.mock import patch

from app.database import Base
from app.schemas import ParsedQueryResponse
from app.services.ai_remote_enrichment import AIRemoteEnrichmentService
from app.services.movie_api_client import MovieAPIClient


SQLALCHEMY_DATABASE_URL = "sqlite:///:memory:"
engine = create_engine(
    SQLALCHEMY_DATABASE_URL,
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def setup_function():
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)


def test_remote_enrichment_prefers_movie_api_client_over_douban_page_search():
    db = TestingSessionLocal()
    try:
        service = AIRemoteEnrichmentService(db)
        remote_movies = [
            {
                "title": "API Movie",
                "original_title": "API Movie",
                "overview": "喜剧 搞笑",
                "director": "Director",
                "actors": "Actor",
                "year": 2024,
                "douban_rating": 7.9,
                "source": "tmdb",
            }
        ]

        with patch.object(service.spider, "search_remote_movies", return_value=remote_movies) as api_mock, \
             patch.object(service.spider, "search_douban_movies", side_effect=AssertionError("should not call douban page search")):
            movies = service.enrich_for_query("搞笑 喜剧", max_remote_movies=8, max_new_embeddings=0)

        assert api_mock.call_count == 1
        assert len(movies) == 1
        assert movies[0].title == "API Movie"
    finally:
        db.close()


def test_movie_api_client_normalizes_tmdb_payload():
    client = MovieAPIClient()
    payload = {
        "id": 123,
        "title": "Interstellar",
        "original_title": "Interstellar",
        "poster_path": "/poster.jpg",
        "overview": "space adventure",
        "release_date": "2014-11-07",
        "vote_average": 8.7,
    }

    movie = client._normalize_movie(payload)

    assert movie["douban_id"] == "tmdb_123"
    assert movie["external_id"] == "123"
    assert movie["source"] == "tmdb"
    assert movie["year"] == 2014
    assert movie["poster_url"].endswith("/poster.jpg")


def test_movie_api_client_builds_multiple_search_keywords_from_parsed_query():
    client = MovieAPIClient()
    parsed = ParsedQueryResponse(
        genres=["喜剧"],
        mood=["轻松"],
        themes=["成长"],
        rewritten_query="搞笑 喜剧电影",
    )

    keywords = client.build_search_keywords("我想看搞笑片", parsed)

    assert keywords[0] == "搞笑 喜剧电影"
    assert "喜剧 轻松 成长" in keywords
    assert "喜剧" in keywords


def test_movie_api_client_tries_multiple_keywords_until_one_returns_results():
    client = MovieAPIClient()
    parsed = ParsedQueryResponse(
        genres=["喜剧"],
        mood=["轻松"],
        rewritten_query="搞笑 喜剧电影",
    )
    seen_keywords = []

    def fake_search_keyword(keyword: str, limit: int):
        seen_keywords.append(keyword)
        if keyword == "喜剧":
            return [{"title": "Hit Movie", "id": 1, "original_title": "Hit Movie"}]
        return []

    with patch.object(client, "_search_movies_by_keyword", side_effect=fake_search_keyword):
        results = client.search_movies("我想看搞笑片", parsed_query=parsed, limit=5)

    assert [item["title"] for item in results] == ["Hit Movie"]
    assert seen_keywords[:2] == ["搞笑 喜剧电影", "喜剧 轻松"]
    assert "喜剧" in seen_keywords
