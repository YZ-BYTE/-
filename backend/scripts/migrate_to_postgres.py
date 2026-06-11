import os
import sys
from sqlalchemy import MetaData, Table, create_engine, inspect, select, text

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.database import Base


SOURCE_SQLITE_URL = os.getenv("SQLITE_DATABASE_URL", "sqlite:///./movie_rating.db")
TARGET_DATABASE_URL = os.getenv("DATABASE_URL")
TABLES = ["users", "movies", "ratings", "favorites", "watch_history"]


def build_engine(url: str):
    connect_args = {"check_same_thread": False} if url.startswith("sqlite") else {}
    return create_engine(url, connect_args=connect_args)


def main():
    if not TARGET_DATABASE_URL:
        raise SystemExit("缺少 DATABASE_URL，无法迁移到 PostgreSQL")

    source_engine = build_engine(SOURCE_SQLITE_URL)
    target_engine = build_engine(TARGET_DATABASE_URL)

    Base.metadata.create_all(bind=target_engine)

    source_metadata = MetaData()
    source_metadata.reflect(bind=source_engine, only=TABLES)
    target_metadata = MetaData()
    target_metadata.reflect(bind=target_engine, only=TABLES)

    inspector = inspect(target_engine)

    with source_engine.connect() as source_conn, target_engine.begin() as target_conn:
        for table_name in TABLES:
            if not inspector.has_table(table_name):
                print(f"跳过不存在的目标表: {table_name}")
                continue

            source_table = Table(table_name, source_metadata, autoload_with=source_engine)
            target_table = Table(table_name, target_metadata, autoload_with=target_engine)
            rows = [dict(row._mapping) for row in source_conn.execute(select(source_table))]

            if not rows:
                print(f"{table_name}: 无数据")
                continue

            target_conn.execute(text(f'TRUNCATE TABLE "{table_name}" RESTART IDENTITY CASCADE'))
            target_conn.execute(target_table.insert(), rows)
            print(f"{table_name}: 已迁移 {len(rows)} 条")

    print("SQLite -> PostgreSQL 迁移完成")


if __name__ == "__main__":
    main()
