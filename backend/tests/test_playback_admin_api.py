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


def override_get_db():
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()


app.dependency_overrides[get_db] = override_get_db
client = TestClient(app)


def setup_function():
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)


def test_get_playback_status_reports_ready_and_missing_counts():
    db = TestingSessionLocal()
    try:
        db.add(Movie(title="Ready Movie", playback_url="https://example.com/1", playback_platform="bilibili", playback_status="ready"))
        db.add(Movie(title="Missing Movie"))
        db.commit()
    finally:
        db.close()

    response = client.get("/api/admin/playback/status")

    assert response.status_code == 200
    payload = response.json()["data"]
    assert payload["total_movies"] == 2
    assert payload["ready_movies"] == 1
    assert payload["missing_movies"] == 1

