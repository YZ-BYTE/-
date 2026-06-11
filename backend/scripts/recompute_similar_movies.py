import argparse
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.database import SessionLocal
from app.services.recommendation import RecommendationService


def main():
    parser = argparse.ArgumentParser(description="Recompute similar movies")
    parser.add_argument("--top-k", type=int, default=20)
    args = parser.parse_args()

    db = SessionLocal()
    try:
        created = RecommendationService(db).recompute_similarities(top_k=args.top_k)
        print(f"movie_similarities: created {created}")
    finally:
        db.close()


if __name__ == "__main__":
    main()
