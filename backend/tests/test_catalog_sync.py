from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.database import Base
from app.models import Movie
from app.services.catalog import CatalogService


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


def test_sync_top_movies_starts_from_first_unseen_top250_page(monkeypatch):
    db = TestingSessionLocal()
    try:
        for index in range(60):
            db.add(
                Movie(
                    douban_id=f"extra-{index}",
                    external_id=f"extra-{index}",
                    title=f"Extra Movie {index}",
                    source="douban",
                )
            )

        for index in range(25):
            db.add(
                Movie(
                    douban_id=f"top-{index}",
                    external_id=f"top-{index}",
                    title=f"Top Movie {index}",
                    source="douban",
                )
            )
        db.commit()

        requested_starts = []

        def fake_get_douban_top250(start: int = 0, limit: int = 25):
            requested_starts.append(start)
            if start == 0:
                return [
                    {"douban_id": f"top-{index}", "title": f"Top Movie {index}", "source": "douban"}
                    for index in range(25)
                ]
            return []

    finally:
        db.close()

    db = TestingSessionLocal()
    try:
        service = CatalogService(db)
        monkeypatch.setattr(service.spider, "get_douban_top250", fake_get_douban_top250)
        service.sync_top_movies(pages=1)
        assert requested_starts == [0, 25]
    finally:
        db.close()
