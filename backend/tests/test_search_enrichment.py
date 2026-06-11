from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.database import Base, get_db
from app.main import app
from app.models import User
from app.utils.security import get_password_hash

SQLALCHEMY_DATABASE_URL = "sqlite:///:memory:"
engine = create_engine(
    SQLALCHEMY_DATABASE_URL,
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def override_get_db():
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()


client = TestClient(app)


def setup_function():
    app.dependency_overrides[get_db] = override_get_db
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)
    db = TestingSessionLocal()
    try:
        db.add(User(email="tester@example.com", username="tester", password_hash=get_password_hash("password123")))
        db.commit()
    finally:
        db.close()


def teardown_function():
    app.dependency_overrides.clear()


def test_search_enriches_catalog_when_local_results_missing(monkeypatch):
    from app.services.spider import MovieSpider

    def fake_search(self, keyword: str, limit: int = 20):
        assert keyword == "邓超"
        return [
            {
                "douban_id": "30282387",
                "title": "银河补习班",
                "original_title": "银河补习班",
                "poster_url": "https://img1.doubanio.com/view/photo/s_ratio_poster/public/p2561280018.webp",
                "director": "邓超",
                "actors": "邓超",
                "year": 2019,
                "douban_rating": 6.2,
                "overview": "test overview",
                "source": "douban",
            }
        ]

    monkeypatch.setattr(MovieSpider, "search_douban_movies", fake_search)

    response = client.get("/api/movies/search", params={"q": "邓超", "page": 1, "limit": 10})
    assert response.status_code == 200

    payload = response.json()
    assert payload["meta"]["total"] == 1
    assert payload["items"][0]["title"] == "银河补习班"
    assert payload["items"][0]["actors"] == "邓超"


def test_refresh_endpoint_returns_catalog_summary(monkeypatch):
    from app.services.catalog import CatalogService

    def fake_preload(self):
        return {
            "now_playing": 5,
            "coming_soon": 6,
            "top_movies": 10,
            "posters_filled": 3,
            "date": "2026-04-25",
        }

    monkeypatch.setattr(CatalogService, "preload_catalog", fake_preload)

    response = client.post("/api/movies/refresh", params={"pages": 2})
    assert response.status_code == 200

    payload = response.json()
    assert payload["code"] == "OK"
    assert payload["data"]["now_playing"] == 5
    assert payload["data"]["coming_soon"] == 6
