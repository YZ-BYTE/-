import os

from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool
from unittest.mock import patch

from app.database import Base, get_db
from app.main import app
from app.models import Favorite, Movie, MovieEmbedding, Rating, User, WatchHistory
from app.services.ai_query_parser import AIQueryParser
from app.services.ai_remote_enrichment import AIRemoteEnrichmentService
from app.services.embedding_service import EmbeddingService
from app.services.spider import MovieSpider
from app.services.vector_search import VectorSearchService
from app.utils.security import create_access_token, get_password_hash


SQLALCHEMY_DATABASE_URL = "sqlite:///:memory:"
engine = create_engine(
    SQLALCHEMY_DATABASE_URL,
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
client = TestClient(app)
ORIGINAL_API_KEY = None
ORIGINAL_BASE_URL = None


def override_get_db():
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()


def setup_function():
    global ORIGINAL_API_KEY, ORIGINAL_BASE_URL
    ORIGINAL_API_KEY = os.environ.pop("OPENAI_API_KEY", None)
    ORIGINAL_BASE_URL = os.environ.pop("OPENAI_BASE_URL", None)
    app.dependency_overrides[get_db] = override_get_db
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)
    db = TestingSessionLocal()
    try:
        user = User(email="ai@example.com", username="ai-user", password_hash=get_password_hash("password123"))
        movies = [
            Movie(title="Interstellar", overview="科幻 太空 冒险 亲情", year=2014, douban_rating=9.4, source="douban"),
            Movie(title="The Martian", overview="科幻 太空 生存 轻松", year=2015, douban_rating=8.5, source="douban"),
            Movie(title="Gone Girl", overview="悬疑 犯罪 黑暗", year=2014, douban_rating=8.7, source="douban"),
        ]
        db.add(user)
        db.add_all(movies)
        db.commit()

        db.add(Favorite(user_id=user.id, movie_id=1))
        db.add(Rating(user_id=user.id, movie_id=1, rating=5))
        db.add(WatchHistory(user_id=user.id, movie_id=2, action_type="view_detail"))

        embedding_service = EmbeddingService()
        for movie in db.query(Movie).all():
            content = embedding_service.build_movie_content(movie)
            embedding, model_name = embedding_service.create_embedding(content)
            db.add(MovieEmbedding(movie_id=movie.id, embedding=embedding, content_text=content, model_name=model_name))
        db.commit()
    finally:
        db.close()


def teardown_function():
    app.dependency_overrides.clear()
    if ORIGINAL_API_KEY is not None:
        os.environ["OPENAI_API_KEY"] = ORIGINAL_API_KEY
    if ORIGINAL_BASE_URL is not None:
        os.environ["OPENAI_BASE_URL"] = ORIGINAL_BASE_URL


def get_headers():
    db = TestingSessionLocal()
    try:
        user = db.query(User).filter(User.email == "ai@example.com").first()
        token = create_access_token({"sub": str(user.id)})
        return {"Authorization": f"Bearer {token}"}
    finally:
        db.close()


def test_ai_search_returns_parsed_query_and_results():
    response = client.post("/api/ai/search", json={"query": "想看高分科幻片", "page": 1, "limit": 5})
    assert response.status_code == 200
    payload = response.json()["data"]
    assert payload["parsed_query"]["intent"] == "movie_discovery"
    assert payload["meta"]["total"] >= 1
    assert payload["results"][0]["movie"]["title"] in {"Interstellar", "The Martian"}


def test_ai_search_returns_query_summary_and_rewrite():
    response = client.post("/api/ai/search", json={"query": "高分科幻，别太压抑", "page": 1, "limit": 5})
    assert response.status_code == 200
    payload = response.json()["data"]
    assert payload["query_summary"]
    assert payload["query_rewrite"]
    assert payload["parsed_query"]["understanding_summary"]
    assert payload["parsed_query"]["rewritten_query"]


def test_for_you_recommendations_support_authenticated_user():
    response = client.get("/api/recommendations/for-you", headers=get_headers())
    assert response.status_code == 200
    items = response.json()["data"]["items"]
    assert len(items) >= 1


def test_profile_preferences_endpoint():
    response = client.get("/api/users/profile-preferences", headers=get_headers())
    assert response.status_code == 200
    payload = response.json()["data"]
    assert "preference_summary" in payload


def test_similar_movies_endpoint():
    response = client.get("/api/recommendations/similar/1")
    assert response.status_code == 200
    items = response.json()["data"]["items"]
    assert len(items) >= 1


def test_ai_search_genre_query_filters_irrelevant_movies():
    db = TestingSessionLocal()
    try:
        romance = Movie(title="Love Story", overview="爱情 恋爱 浪漫 情感", year=2010, douban_rating=8.2, source="douban")
        racing = Movie(title="Racing Dream", overview="赛车 喜剧 励志", year=2025, douban_rating=7.0, source="maoyan")
        db.add_all([romance, racing])
        db.commit()

        embedding_service = EmbeddingService()
        for movie in [romance, racing]:
            content = embedding_service.build_movie_content(movie)
            embedding, model_name = embedding_service.create_embedding(content)
            db.add(MovieEmbedding(movie_id=movie.id, embedding=embedding, content_text=content, model_name=model_name))
        db.commit()
    finally:
        db.close()

    response = client.post("/api/ai/search", json={"query": "爱情", "page": 1, "limit": 10})
    assert response.status_code == 200
    titles = [item["movie"]["title"] for item in response.json()["data"]["results"]]
    assert "Love Story" in titles
    assert "Racing Dream" not in titles


def test_vector_search_does_not_backfill_missing_movie_embeddings_during_request():
    db = TestingSessionLocal()
    try:
        db.add(Movie(title="No Embedding Movie", overview="绉戝够 鍠滃墽", year=2020, douban_rating=8.1, source="douban"))
        db.commit()
        movies = db.query(Movie).order_by(Movie.id.asc()).all()
        service = VectorSearchService(db)

        with patch.object(service.embedding_service, "create_embedding", return_value=([0.1] * 64, "mock-model")) as mocked:
            service.embedding_service.client = object()
            service.embedding_service.used_openai = True
            service.search_movies("绉戝够", movies, top_k=5)

        assert mocked.call_count == 1
        assert service.provider == "hybrid_partial_fallback"
        assert service.fallback_reason == "missing_movie_embeddings"
    finally:
        db.close()


def test_vector_search_reuses_existing_embeddings_without_regeneration():
    db = TestingSessionLocal()
    try:
        movies = db.query(Movie).order_by(Movie.id.asc()).all()
        service = VectorSearchService(db)

        with patch.object(service.embedding_service, "create_embedding", return_value=([0.1] * 64, "mock-model")) as mocked:
            service.embedding_service.client = object()
            service.embedding_service.used_openai = True
            service.search_movies("绉戝够", movies, top_k=5)

        assert mocked.call_count == 1
        assert service.provider == "embedding"
        assert service.fallback_reason is None
    finally:
        db.close()


def test_remote_enrichment_limits_new_embeddings_and_reuses_existing_ones():
    db = TestingSessionLocal()
    try:
        db.query(MovieEmbedding).delete()
        db.query(Movie).delete()
        db.commit()

        existing_movies = [
            Movie(title="Funny Old One", overview="鍠滃墽 鎼炵瑧 杞绘澗", year=2010, douban_rating=8.4, source="douban"),
            Movie(title="Funny Old Two", overview="鍠滃墽 鎼炵瑧", year=2012, douban_rating=8.2, source="douban"),
        ]
        db.add_all(existing_movies)
        db.commit()

        embedding_service = EmbeddingService()
        for movie in db.query(Movie).all():
            content = embedding_service.build_movie_content(movie)
            embedding, model_name = embedding_service.create_embedding(content)
            db.add(MovieEmbedding(movie_id=movie.id, embedding=embedding, content_text=content, model_name=model_name))
        db.commit()
        remote_movies = [
            {
                "title": "Funny Old One",
                "original_title": "Funny Old One",
                "overview": "鍠滃墽 鎼炵瑧 杞绘澗",
                "director": "Existing Director",
                "actors": "Existing Actor",
                "year": 2010,
                "douban_rating": 8.4,
                "source": "douban",
            },
            {
                "title": "Remote Funny 1",
                "original_title": "Remote Funny 1",
                "overview": "鍠滃墽 鎼炵瑧 杞绘澗",
                "director": "Director 1",
                "actors": "Actor 1",
                "year": 2020,
                "douban_rating": 7.8,
                "source": "douban",
            },
            {
                "title": "Remote Funny 2",
                "original_title": "Remote Funny 2",
                "overview": "鍠滃墽 鎼炵瑧 杞绘澗",
                "director": "Director 2",
                "actors": "Actor 2",
                "year": 2021,
                "douban_rating": 7.7,
                "source": "douban",
            },
            {
                "title": "Remote Funny 3",
                "original_title": "Remote Funny 3",
                "overview": "鍠滃墽 鎼炵瑧 杞绘澗",
                "director": "Director 3",
                "actors": "Actor 3",
                "year": 2022,
                "douban_rating": 7.6,
                "source": "douban",
            },
            {
                "title": "Remote Funny 4",
                "original_title": "Remote Funny 4",
                "overview": "鍠滃墽 鎼炵瑧 杞绘澗",
                "director": "Director 4",
                "actors": "Actor 4",
                "year": 2023,
                "douban_rating": 7.5,
                "source": "douban",
            },
        ]

        service = AIRemoteEnrichmentService(db)
        with patch.object(MovieSpider, "search_douban_movies", return_value=remote_movies), \
             patch.object(EmbeddingService, "create_embedding", return_value=([0.1] * 64, "mock-model")) as mocked:
            service.embedding_service.client = object()
            service.embedding_service.used_openai = True
            movies = service.enrich_for_query("鍠滃墽 鎼炵瑧", max_remote_movies=8, max_new_embeddings=3)

        assert len(movies) == 5
        assert mocked.call_count == 3
        assert db.query(MovieEmbedding).count() == 5
    finally:
        db.close()


def test_ai_search_reports_remote_enrichment_when_local_results_are_too_few():
    db = TestingSessionLocal()
    try:
        db.query(MovieEmbedding).delete()
        db.query(Movie).delete()
        db.commit()
        db.add(Movie(title="Only Local", overview="鍠滃墽", year=2010, douban_rating=7.0, source="douban"))
        db.commit()
    finally:
        db.close()

    remote_movies = [
        {
            "title": "Remote Funny 1",
            "original_title": "Remote Funny 1",
            "overview": "鍠滃墽 鎼炵瑧 杞绘澗",
            "director": "Director 1",
            "actors": "Actor 1",
            "year": 2020,
            "douban_rating": 7.8,
            "source": "douban",
        },
        {
            "title": "Remote Funny 2",
            "original_title": "Remote Funny 2",
            "overview": "鍠滃墽 鎼炵瑧 杞绘澗",
            "director": "Director 2",
            "actors": "Actor 2",
            "year": 2021,
            "douban_rating": 7.7,
            "source": "douban",
        },
        {
            "title": "Remote Funny 3",
            "original_title": "Remote Funny 3",
            "overview": "鍠滃墽 鎼炵瑧 杞绘澗",
            "director": "Director 3",
            "actors": "Actor 3",
            "year": 2022,
            "douban_rating": 7.6,
            "source": "douban",
        },
    ]

    def fake_parse(self, query: str):
        return AIQueryParser._finalize(
            self,
            AIQueryParser._parse_with_rules(self, "鍠滃墽 鎼炵瑧 杞绘澗"),
            query,
        )

    with patch.object(AIQueryParser, "parse", fake_parse), \
         patch.object(MovieSpider, "search_douban_movies", return_value=remote_movies), \
         patch.object(EmbeddingService, "create_embedding", return_value=([0.1] * 64, "mock-model")):
        response = client.post("/api/ai/search", json={"query": "鎴戞兂鐪嬫悶绗戠墖", "page": 1, "limit": 5})

    assert response.status_code == 200
    payload = response.json()["data"]
    assert payload["retrieval_provider"].startswith("remote_enriched_")
