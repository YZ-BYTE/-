import os
from sqlalchemy import create_engine, inspect, text
from sqlalchemy.orm import declarative_base
from sqlalchemy.orm import sessionmaker

DEFAULT_SQLITE_URL = "sqlite:///./movie_rating.db"
SQLALCHEMY_DATABASE_URL = os.getenv("DATABASE_URL", DEFAULT_SQLITE_URL)

connect_args = {}
if SQLALCHEMY_DATABASE_URL.startswith("sqlite"):
    connect_args["check_same_thread"] = False

engine = create_engine(
    SQLALCHEMY_DATABASE_URL, connect_args=connect_args
)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()


def ensure_schema() -> None:
    inspector = inspect(engine)
    if not inspector.has_table("users") or not inspector.has_table("movies") or not inspector.has_table("ratings"):
        return

    dialect = engine.dialect.name
    statements = []

    existing_user_columns = {column["name"] for column in inspector.get_columns("users")}
    if "updated_at" not in existing_user_columns:
        if dialect == "sqlite":
            statements.append("ALTER TABLE users ADD COLUMN updated_at DATETIME")
        else:
            statements.append("ALTER TABLE users ADD COLUMN updated_at TIMESTAMP")

    existing_movie_columns = {column["name"] for column in inspector.get_columns("movies")}
    movie_additions = {
        "external_id": "VARCHAR(100)",
        "original_title": "VARCHAR(255)",
        "local_poster_path": "VARCHAR(500)",
        "playback_url": "VARCHAR(500)",
        "playback_platform": "VARCHAR(100)",
        "playback_status": "VARCHAR(50)",
        "overview": "TEXT",
        "country": "VARCHAR(100)",
        "language": "VARCHAR(100)",
        "runtime": "INTEGER",
        "updated_at": "TIMESTAMP" if dialect != "sqlite" else "DATETIME",
    }
    for column_name, column_type in movie_additions.items():
        if column_name not in existing_movie_columns:
            statements.append(f"ALTER TABLE movies ADD COLUMN {column_name} {column_type}")
    if "playback_status" not in existing_movie_columns and "trailer_status" in existing_movie_columns:
        statements.append("UPDATE movies SET playback_status = trailer_status WHERE playback_status IS NULL")
    if "playback_url" not in existing_movie_columns and "trailer_url" in existing_movie_columns:
        statements.append("UPDATE movies SET playback_url = trailer_url WHERE playback_url IS NULL")
    if "playback_platform" not in existing_movie_columns and "trailer_platform" in existing_movie_columns:
        statements.append("UPDATE movies SET playback_platform = trailer_platform WHERE playback_platform IS NULL")

    existing_rating_columns = {column["name"] for column in inspector.get_columns("ratings")}
    if "updated_at" not in existing_rating_columns:
        if dialect == "sqlite":
            statements.append("ALTER TABLE ratings ADD COLUMN updated_at DATETIME")
        else:
            statements.append("ALTER TABLE ratings ADD COLUMN updated_at TIMESTAMP")

    with engine.begin() as connection:
        for statement in statements:
            connection.execute(text(statement))

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
