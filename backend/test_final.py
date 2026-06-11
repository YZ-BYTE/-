from app.services.spider import MovieSpider

spider = MovieSpider()
print("Testing get_maoyan_coming_soon()...")
movies = spider.get_maoyan_coming_soon()
print(f"Result: {len(movies)} movies")

if movies:
    print("\nFirst 5 coming soon movies:")
    for i, m in enumerate(movies[:5], 1):
        print(f"{i}. {m.get('title')}")
        print(f"   Source: {m.get('source')}")
        if m.get('release_date'):
            print(f"   Release: {m.get('release_date')}")
        print()
else:
    print("No movies found!")
