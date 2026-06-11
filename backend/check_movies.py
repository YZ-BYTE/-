import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app.database import SessionLocal
from app.models import Movie

db = SessionLocal()
try:
    print(f'电影数量: {db.query(Movie).count()}')
    print('前5部电影:')
    for movie in db.query(Movie).limit(5).all():
        print(f'ID: {movie.id}, 标题: {movie.title}, 评分: {movie.average_rating}')
finally:
    db.close()
