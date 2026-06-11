import argparse
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.database import SessionLocal, ensure_schema
from app.services.catalog import CatalogService


def main():
    parser = argparse.ArgumentParser(description="批量回填电影海报到本地静态缓存")
    parser.add_argument("--batch-size", type=int, default=200, help="每批提交一次数据库事务")
    args = parser.parse_args()

    ensure_schema()
    db = SessionLocal()
    try:
        service = CatalogService(db)
        result = service.cache_all_posters(batch_size=args.batch_size)
        print(result)
    finally:
        db.close()


if __name__ == "__main__":
    main()
