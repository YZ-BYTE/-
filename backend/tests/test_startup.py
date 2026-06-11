from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.database import Base
from app.main import should_preload_catalog
from app.models import Movie, User
from app.utils.security import get_password_hash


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


def test_should_preload_catalog_for_empty_database():
    db = TestingSessionLocal()
    try:
        assert should_preload_catalog(db) is True
    finally:
        db.close()


def test_should_not_preload_catalog_when_movies_exist():
    db = TestingSessionLocal()
    try:
        db.add(Movie(title="Existing Movie", source="douban"))
        db.commit()

        assert should_preload_catalog(db) is False
    finally:
        db.close()


def test_should_not_preload_catalog_when_users_exist():
    db = TestingSessionLocal()
    try:
        db.add(
            User(
                email="tester@example.com",
                username="tester",
                password_hash=get_password_hash("password123"),
            )
        )
        db.commit()

        assert should_preload_catalog(db) is False
    finally:
        db.close()
