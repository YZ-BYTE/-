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


def test_get_movie_detail_returns_playable_full_movie_fields():
    db = TestingSessionLocal()
    try:
        movie = Movie(
            title="Playable Full Movie",
            douban_id="playable-1",
            playback_url="https://licensed.example.com/movies/1",
            playback_platform="licensed_partner",
            playback_status="ready",
        )
        db.add(movie)
        db.commit()
        db.refresh(movie)
        movie_id = movie.id
    finally:
        db.close()

    response = client.get(f"/api/movies/{movie_id}")

    assert response.status_code == 200
    payload = response.json()
    assert payload["playback_url"] == "https://licensed.example.com/movies/1"
    assert payload["playback_platform"] == "licensed_partner"
    assert payload["playback_status"] == "ready"
    assert payload["is_playable"] is True


def test_get_movie_detail_marks_missing_full_movie_link_as_not_playable():
    db = TestingSessionLocal()
    try:
        movie = Movie(
            title="Unavailable Full Movie",
            douban_id="playable-2",
        )
        db.add(movie)
        db.commit()
        db.refresh(movie)
        movie_id = movie.id
    finally:
        db.close()

    response = client.get(f"/api/movies/{movie_id}")

    assert response.status_code == 200
    payload = response.json()
    assert payload["playback_url"] is None
    assert payload["playback_platform"] is None
    assert payload["playback_status"] == "unavailable"
    assert payload["is_playable"] is False
