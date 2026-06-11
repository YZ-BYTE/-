import requests
from bs4 import BeautifulSoup
import re

headers = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
    "Accept-Language": "zh-CN,zh;q=0.9,en;q=0.8",
    "Referer": "https://maoyan.com/"
}

url = "https://maoyan.com/films?showType=2"
response = requests.get(url, headers=headers, timeout=15)
soup = BeautifulSoup(response.text, 'html.parser')

movie_items = soup.find_all("div", class_="movie-item film-channel")
print(f"Found {len(movie_items)} movie items\n")

movies = []
for i, item in enumerate(movie_items):
    try:
        link_tag = item.find("a", href=True)
        if not link_tag or "/films/" not in (link_tag.get("href") or ""):
            print(f"[{i+1}] SKIP: No valid link")
            continue
        
        href = link_tag.get("href", "")
        movie_id = href.replace("/films/", "")
        
        img_tag = item.find("img", attrs={"data-src": True})
        poster_url = img_tag.get("data-src") if img_tag else None
        
        hover_div = item.find("div", class_="movie-item-hover")
        title = None
        release_date = None
        actors = None
        
        if hover_div:
            name_span = hover_div.find("span", class_="name")
            if name_span:
                title = name_span.text.strip()
            
            info_divs = hover_div.find_all("div", class_="movie-hover-title")
            for div in info_divs:
                text = div.text.strip()
                if "上映时间" in text:
                    release_date = text.replace("上映时间:", "").strip()
                elif "主演" in text:
                    actors = text.replace("主演:", "").strip()
        
        print(f"[{i+1}] ID: {movie_id}, Title: {title}, Poster: {'Yes' if poster_url else 'No'}")
        
        if title:
            movies.append({
                "maoyan_id": movie_id,
                "title": title,
                "poster_url": poster_url,
                "release_date": release_date,
                "actors": actors
            })
    except Exception as e:
        print(f"[{i+1}] ERROR: {e}")

print(f"\n✅ Successfully parsed {len(movies)} movies")
if movies:
    print("\nFirst 3 movies:")
    for m in movies[:3]:
        print(f"  - {m['title']}")
