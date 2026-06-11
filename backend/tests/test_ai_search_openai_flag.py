import os

from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.database import Base, get_db
from app.main import app
from app.models import Movie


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
        db.add(Movie(title="Interstellar", overview="科幻 太空 冒险 亲情", year=2014, douban_rating=9.4, source="douban"))
        db.commit()
    finally:
        db.close()


def teardown_function():
    app.dependency_overrides.clear()
    if ORIGINAL_API_KEY is not None:
        os.environ["OPENAI_API_KEY"] = ORIGINAL_API_KEY
    if ORIGINAL_BASE_URL is not None:
        os.environ["OPENAI_BASE_URL"] = ORIGINAL_BASE_URL


def test_ai_search_reports_ai_unavailable_when_openai_not_used():
    response = client.post("/api/ai/search", json={"query": "科幻", "page": 1, "limit": 5})
    assert response.status_code == 200
    payload = response.json()["data"]
    assert payload["openai_used"] is False
    assert payload["parsing_provider"] == "local_rules"
    assert payload["retrieval_provider"] == "ai_curated_unavailable"
    assert payload["retrieval_fallback_reason"] == "no_ai_client"
    assert payload["results"] == []
