from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.database import Base
from app.models import Movie
from app.services.curated_catalog import upsert_curated_movies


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


def test_upsert_curated_movies_enriches_existing_movie_without_duplicate():
    db = TestingSessionLocal()
    try:
        db.add(Movie(title="功夫", douban_id="existing-001", source="douban"))
        db.commit()

        stats = upsert_curated_movies(
            db,
            [
                {
                    "title": "功夫",
                    "original_title": "Kung Fu Hustle",
                    "overview": "喜剧 搞笑 动作 轻松，小人物误入江湖纷争，最终成长为真正高手。",
                    "director": "周星驰",
                    "actors": "周星驰, 元秋, 元华",
                    "year": 2004,
                    "douban_rating": 8.9,
                    "country": "中国香港",
                    "language": "粤语",
                    "runtime": 99,
                }
            ],
        )

        movie = db.query(Movie).filter(Movie.title == "功夫").one()
        assert db.query(Movie).count() == 1
        assert stats == {"created": 0, "updated": 1}
        assert movie.douban_id == "existing-001"
        assert movie.director == "周星驰"
        assert "喜剧 搞笑" in movie.overview
    finally:
        db.close()


def test_upsert_curated_movies_creates_new_movie_when_missing():
    db = TestingSessionLocal()
    try:
        stats = upsert_curated_movies(
            db,
            [
                {
                    "title": "年会不能停！",
                    "original_title": "Johnny Keep Walking!",
                    "overview": "喜剧 职场 搞笑 轻松，工厂工人误入集团总部，在荒诞流程中一路闯关。",
                    "director": "董润年",
                    "actors": "大鹏, 白客, 庄达菲",
                    "year": 2023,
                    "douban_rating": 8.1,
                    "country": "中国大陆",
                    "language": "普通话",
                    "runtime": 117,
                }
            ],
        )

        movie = db.query(Movie).filter(Movie.title == "年会不能停！").one()
        assert stats == {"created": 1, "updated": 0}
        assert movie.source == "curated"
        assert movie.runtime == 117
    finally:
        db.close()
