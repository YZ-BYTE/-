from app.services.spider import MovieSpider
import json

spider = MovieSpider()
movies = spider.get_maoyan_coming_soon()
print(f'Coming soon movies: {len(movies)}')
for m in movies[:5]:
    print(f"  - {m.get('title')} (ID: {m.get('maoyan_id')})")
    if m.get('release_date'):
        print(f"    Release: {m.get('release_date')}")
