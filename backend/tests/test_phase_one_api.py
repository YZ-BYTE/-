from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool
from datetime import date, timedelta
from app.database import Base, get_db
from app.main import app
from app.models import Movie, User
from app.services.catalog import CatalogService
from app.utils.security import create_access_token, get_password_hash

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
        user = User(email="tester@example.com", username="tester", password_hash=get_password_hash("password123"))
        movie = Movie(
            title="Interstellar",
            douban_id="db_1",
            external_id="db_1",
            source="douban",
            year=2014,
            douban_rating=9.4,
            overview="A space exploration story.",
        )
        db.add_all([user, movie])
        db.commit()
    finally:
        db.close()


def teardown_function():
    app.dependency_overrides.clear()


def get_auth_headers():
    db = TestingSessionLocal()
    try:
        user = db.query(User).filter(User.email == "tester@example.com").first()
        token = create_access_token({"sub": str(user.id)})
        return {"Authorization": f"Bearer {token}"}
    finally:
        db.close()


def test_favorite_and_history_flow():
    headers = get_auth_headers()

    favorite_response = client.post("/api/favorites/1", headers=headers)
    assert favorite_response.status_code == 200
    assert favorite_response.json()["data"]["favorited"] is True

    status_response = client.get("/api/favorites/1/status", headers=headers)
    assert status_response.status_code == 200
    assert status_response.json()["data"] == {"movie_id": 1, "favorited": True}

    history_response = client.post("/api/history/view", headers=headers, json={"movie_id": 1})
    assert history_response.status_code == 200
    assert history_response.json()["data"]["action_type"] == "view_detail"

    list_response = client.get("/api/history", headers=headers)
    assert list_response.status_code == 200
    assert list_response.json()["data"]["meta"]["total"] == 1


def test_search_and_rating_flow():
    headers = get_auth_headers()

    search_response = client.get("/api/movies/search", params={"q": "Inter", "page": 1, "limit": 10})
    assert search_response.status_code == 200
    assert search_response.json()["meta"]["total"] == 1
    assert search_response.json()["items"][0]["title"] == "Interstellar"

    rating_response = client.post("/api/movies/1/rating", headers=headers, json={"rating": 5})
    assert rating_response.status_code == 200
    assert rating_response.json()["rating"] == 5

    profile_ratings_response = client.get("/api/users/ratings", headers=headers)
    assert profile_ratings_response.status_code == 200
    assert profile_ratings_response.json()[0]["movie"]["title"] == "Interstellar"


def test_home_schedules_background_poster_cache(monkeypatch):
    captured = []

    def fake_schedule(self, movies):
        captured.append([movie.id for movie in movies if not movie.local_poster_path])
        return len(captured[-1])

    monkeypatch.setattr(CatalogService, "schedule_poster_cache_for_movies", fake_schedule)

    db = TestingSessionLocal()
    try:
        movie = db.query(Movie).filter(Movie.id == 1).first()
        movie.poster_url = "https://example.com/interstellar.jpg"
        movie.local_poster_path = None
        db.commit()
    finally:
        db.close()

    response = client.get("/api/movies/home")

    assert response.status_code == 200
    assert captured == [[1, 1]]


def test_detail_schedules_background_poster_cache(monkeypatch):
    captured = []

    def fake_schedule(self, movies):
        captured.append([movie.id for movie in movies if not movie.local_poster_path])
        return len(captured[-1])

    monkeypatch.setattr(CatalogService, "schedule_poster_cache_for_movies", fake_schedule)

    db = TestingSessionLocal()
    try:
        movie = db.query(Movie).filter(Movie.id == 1).first()
        movie.poster_url = "https://example.com/interstellar.jpg"
        movie.local_poster_path = None
        db.commit()
    finally:
        db.close()

    response = client.get("/api/movies/1")

    assert response.status_code == 200
    assert captured == [[1]]


def test_now_playing_excludes_future_release_dates():
    today = date.today()

    db = TestingSessionLocal()
    try:
        db.add_all(
            [
                Movie(
                    title="Released Maoyan Movie",
                    source="maoyan",
                    release_date=(today - timedelta(days=1)).isoformat(),
                    playback_status=None,
                ),
                Movie(
                    title="Upcoming Maoyan Movie",
                    source="maoyan",
                    release_date=(today + timedelta(days=7)).isoformat(),
                    playback_status=None,
                ),
            ]
        )
        db.commit()
    finally:
        db.close()

    response = client.get("/api/movies/now-playing")

    assert response.status_code == 200
    titles = [item["title"] for item in response.json()]
    assert "Released Maoyan Movie" in titles
    assert "Upcoming Maoyan Movie" not in titles


def test_coming_soon_excludes_today_release_dates():
    today = date.today()

    db = TestingSessionLocal()
    try:
        db.add_all(
            [
                Movie(
                    title="Today Release Movie",
                    source="maoyan",
                    release_date=today.isoformat(),
                    playback_status=None,
                ),
                Movie(
                    title="Future Release Movie",
                    source="maoyan",
                    release_date=(today + timedelta(days=7)).isoformat(),
                    playback_status=None,
                ),
            ]
        )
        db.commit()
    finally:
        db.close()

    response = client.get("/api/movies/coming-soon")

    assert response.status_code == 200
    titles = [item["title"] for item in response.json()]
    assert "Future Release Movie" in titles
    assert "Today Release Movie" not in titles
