import argparse
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.database import SessionLocal
from app.services.catalog import CatalogService


def main():
    parser = argparse.ArgumentParser(description="同步电影目录数据")
    parser.add_argument("--now-playing", action="store_true", help="同步正在上映")
    parser.add_argument("--coming-soon", action="store_true", help="同步即将上映")
    parser.add_argument("--top-pages", type=int, default=0, help="同步豆瓣高分片页数，每页 25 条")
    parser.add_argument("--backfill-posters", type=int, default=0, help="补全缺失海报数量")
    parser.add_argument("--cache-all-posters", action="store_true", help="批量缓存所有已有海报到本地")
    parser.add_argument("--all", action="store_true", help="执行完整预加载")
    args = parser.parse_args()

    db = SessionLocal()
    try:
        service = CatalogService(db)

        if args.all:
            result = service.preload_catalog()
            print(result)
            return

        result = {
            "now_playing": 0,
            "coming_soon": 0,
            "top_movies": 0,
            "posters_filled": 0,
            "poster_cache": None,
        }

        if args.now_playing:
            result["now_playing"] = service.sync_now_playing()
        if args.coming_soon:
            result["coming_soon"] = service.sync_coming_soon()
        if args.top_pages > 0:
            result["top_movies"] = service.sync_top_movies(pages=args.top_pages)
        if args.backfill_posters > 0:
            result["posters_filled"] = service.backfill_missing_posters(limit=args.backfill_posters)
        if args.cache_all_posters:
            result["poster_cache"] = service.cache_all_posters()

        print(result)
    finally:
        db.close()


if __name__ == "__main__":
    main()
