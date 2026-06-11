import requests
from bs4 import BeautifulSoup
from typing import Optional, Dict, List
import re
import json
from urllib.parse import parse_qs, unquote, urlparse
from app.schemas import ParsedQueryResponse
from app.services.movie_api_client import MovieAPIClient

class MovieSpider:
    def __init__(self):
        self.movie_api_client = MovieAPIClient()
        self.headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
            "Accept-Language": "zh-CN,zh;q=0.9,en;q=0.8",
            "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8",
            "Referer": "https://maoyan.com/"
        }
        self.timeout = 15

    def search_remote_movies(self, keyword: str, parsed_query: ParsedQueryResponse | None = None, limit: int = 20) -> List[Dict]:
        remote_movies = self.movie_api_client.search_movies(keyword, parsed_query=parsed_query, limit=limit)
        if remote_movies:
            return remote_movies
        return self.search_douban_movies(keyword, limit=limit)

    def scrape_douban(self, movie_id: str) -> Optional[Dict]:
        url = f"https://movie.douban.com/subject/{movie_id}/"
        try:
            response = requests.get(url, headers=self.headers, timeout=self.timeout)
            response.raise_for_status()
            soup = BeautifulSoup(response.text, 'html.parser')

            title = soup.find("span", property="v:itemreviewed")
            title = title.text if title else None

            year = soup.find("span", class_="year")
            year = int(year.text.strip("()")) if year and year.text.strip("()").isdigit() else None

            rating_elem = soup.find("strong", property="v:average")
            rating = float(rating_elem.text) if rating_elem else None

            poster = soup.find("img", rel="v:image")
            poster_url = poster.get("src") if poster else None

            director_elem = soup.find("a", rel="v:directedBy")
            director = director_elem.text if director_elem else None

            actors = soup.find_all("a", rel="v:starring")
            actors = ", ".join([a.text for a in actors[:5]]) if actors else None

            return {
                "douban_id": movie_id,
                "title": title,
                "poster_url": poster_url,
                "director": director,
                "actors": actors,
                "year": year,
                "douban_rating": rating,
                "source": "douban"
            }
        except Exception as e:
            return None

    def search_douban_poster(self, title: str) -> Optional[str]:
        if not title:
            return None

        url = "https://movie.douban.com/j/subject_suggest"
        headers = {
            **self.headers,
            "Referer": "https://movie.douban.com/",
            "Accept": "application/json,text/plain,*/*",
        }
        try:
            response = requests.get(url, params={"q": title}, headers=headers, timeout=self.timeout)
            response.raise_for_status()
            data = response.json()
            if not data:
                return None

            normalized_title = title.strip().lower()
            for item in data:
                candidate_title = (item.get("title") or "").strip().lower()
                if candidate_title == normalized_title and item.get("img"):
                    return item.get("img")

            first_item = data[0]
            return first_item.get("img")
        except Exception:
            return None

    def search_douban_movies(self, keyword: str, limit: int = 20) -> List[Dict]:
        if not keyword:
            return []

        url = "https://www.douban.com/search"
        headers = {
            **self.headers,
            "Referer": "https://www.douban.com/",
        }
        try:
            response = requests.get(
                url,
                params={"cat": "1002", "q": keyword},
                headers=headers,
                timeout=20,
            )
            response.raise_for_status()
            soup = BeautifulSoup(response.text, "html.parser")
            results = []

            for result in soup.select(".result")[:limit]:
                title_link = result.select_one("h3 a")
                if not title_link:
                    continue

                href = title_link.get("href") or ""
                douban_id = self._extract_douban_subject_id(href)
                title = title_link.get_text(" ", strip=True)
                poster = result.select_one(".pic img")
                cast_info = result.select_one(".subject-cast")
                rating_info = result.select_one(".rating_nums")
                description = result.select_one(".content p")

                original_title = None
                director = None
                actors = None
                year = None

                cast_text = cast_info.get_text(" ", strip=True) if cast_info else ""
                if cast_text:
                    cast_text = cast_text.replace("原名:", "", 1).strip()
                    parts = [part.strip() for part in cast_text.split("/") if part.strip()]
                    if parts:
                        original_title = parts[0] or None
                    if len(parts) >= 2:
                        director = parts[1] or None
                    if len(parts) >= 3:
                        actors = parts[2] or None
                    if parts:
                        year_match = re.search(r"(19|20)\d{2}", parts[-1])
                        if year_match:
                            year = int(year_match.group(0))

                results.append({
                    "douban_id": douban_id,
                    "title": title,
                    "original_title": original_title,
                    "poster_url": poster.get("src") if poster else None,
                    "director": director,
                    "actors": actors,
                    "year": year,
                    "douban_rating": float(rating_info.get_text(strip=True)) if rating_info else None,
                    "overview": description.get_text(" ", strip=True) if description else None,
                    "source": "douban",
                })

            return results
        except Exception:
            return []

    def _extract_douban_subject_id(self, url: str) -> Optional[str]:
        if not url:
            return None

        decoded_url = url
        if "douban.com/link2/" in url:
            parsed = urlparse(url)
            redirect_url = parse_qs(parsed.query).get("url", [None])[0]
            decoded_url = unquote(redirect_url) if redirect_url else url

        match = re.search(r"/subject/(\d+)/", decoded_url)
        if match:
            return match.group(1)
        return None

    def scrape_maoyan(self, movie_id: str) -> Optional[Dict]:
        url = f"https://piaofang.maoyan.com/movie/{movie_id}"
        try:
            response = requests.get(url, headers=self.headers, timeout=self.timeout)
            response.raise_for_status()
            soup = BeautifulSoup(response.text, 'html.parser')

            title_elem = soup.find("div", class_="movie-title")
            title = title_elem.text.strip() if title_elem else None

            rating_elem = soup.find("div", class_="rating")
            rating = float(rating_elem.text) if rating_elem and rating_elem.text.strip().replace(".", "").isdigit() else None

            if title:
                return {
                    "title": title,
                    "douban_rating": rating,
                    "source": "maoyan"
                }
            return None
        except Exception:
            return None

    def get_maoyan_now_playing(self) -> List[Dict]:
        movies = []
        url = "https://m.maoyan.com/ajax/movieOnInfoList"
        try:
            response = requests.get(url, headers=self.headers, timeout=self.timeout)
            response.raise_for_status()
            data = response.json()
            
            if data and "movieList" in data:
                for item in data["movieList"]:
                    movie = {
                        "maoyan_id": item.get("id"),
                        "title": item.get("nm"),
                        "poster_url": item.get("img"),
                        "douban_rating": float(item.get("sc", 0)) if item.get("sc") else None,
                        "year": 2025,
                        "source": "maoyan"
                    }
                    if movie["poster_url"]:
                        movie["poster_url"] = movie["poster_url"].replace("w.h", "300.400")
                    movies.append(movie)
            return movies
        except Exception as e:
            pass
        
        url = "https://maoyan.com/films?showType=1"
        try:
            response = requests.get(url, headers=self.headers, timeout=self.timeout)
            response.raise_for_status()
            
            movies_data = re.findall(r'<div class="movie-item film-channel[^"]*"[^>]*data-val="\{movieId:(\d+)\}">.*?<img[^>]*data-src="([^"]+)"[^>]*>.*?<span class="name[^"]*"[^>]*>([^<]+)</span>.*?<span class="stonefont[^"]*"[^>]*>([^<]*)</span>', response.text, re.DOTALL)
            
            for match in movies_data[:20]:
                movie_id, poster, title, rating = match
                poster_url = poster.replace("w.h", "300.400") if poster else None
                try:
                    rating_val = float(rating) if rating and rating.replace(".", "").isdigit() else None
                except:
                    rating_val = None
                    
                movies.append({
                    "maoyan_id": movie_id,
                    "title": title.strip(),
                    "poster_url": poster_url,
                    "douban_rating": rating_val,
                    "year": 2025,
                    "source": "maoyan"
                })
            return movies
        except Exception as e:
            return []

    def get_maoyan_coming_soon(self) -> List[Dict]:
        movies = []
        
        url = "https://m.maoyan.com/ajax/comingList"
        try:
            response = requests.get(url, headers=self.headers, timeout=self.timeout)
            response.raise_for_status()
            data = response.json()
            
            if data and "movieList" in data and len(data["movieList"]) > 0:
                for item in data["movieList"]:
                    movie = {
                        "maoyan_id": item.get("id"),
                        "title": item.get("nm"),
                        "poster_url": item.get("img"),
                        "year": 2025,
                        "source": "maoyan",
                        "release_date": item.get("rt"),
                        "actors": item.get("star")
                    }
                    if movie["poster_url"]:
                        movie["poster_url"] = movie["poster_url"].replace("w.h", "300.400")
                    movies.append(movie)
                
                if movies:
                    return movies
        except Exception as e:
            pass
        
        try:
            douban_movies = self._get_douban_coming_soon()
            if douban_movies:
                return douban_movies
        except Exception as e:
            pass
        
        url = "https://maoyan.com/films?showType=2"
        try:
            headers = {
                **self.headers,
                "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
                "Accept-Encoding": "gzip, deflate, br",
                "Connection": "keep-alive",
                "Upgrade-Insecure-Requests": "1"
            }
            response = requests.get(url, headers=headers, timeout=self.timeout)
            response.raise_for_status()
            soup = BeautifulSoup(response.text, 'html.parser')
            
            movie_items = soup.find_all("div", class_="movie-item film-channel")
            
            for item in movie_items[:20]:
                try:
                    link_tag = item.find("a", href=True)
                    if not link_tag or "/films/" not in (link_tag.get("href") or ""):
                        continue
                    
                    href = link_tag.get("href", "")
                    movie_id = href.replace("/films/", "")
                    
                    img_tag = item.find("img", attrs={"data-src": True})
                    poster_url = img_tag.get("data-src") if img_tag else None
                    if poster_url and "imageView2" in poster_url:
                        poster_url = re.sub(r'w/\d+/h/\d+', 'w/300/h/400', poster_url)
                    
                    hover_div = item.find("div", class_="movie-item-hover")
                    title = None
                    release_date = None
                    actors = None
                    genre = None
                    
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
                            elif "类型" in text:
                                genre = text.replace("类型:", "").strip()
                    
                    if title:
                        year_match = re.search(r'(\d{4})', release_date) if release_date else None
                        movie = {
                            "maoyan_id": movie_id,
                            "title": title,
                            "poster_url": poster_url,
                            "year": int(year_match.group(1)) if year_match else 2025,
                            "source": "maoyan",
                            "release_date": release_date,
                            "actors": actors,
                            "genre": genre
                        }
                        movies.append(movie)
                except Exception as e:
                    continue
            
            return movies
        except Exception as e:
            return []
    
    def _get_douban_coming_soon(self) -> List[Dict]:
        movies = []
        url = "https://movie.douban.com/cinema/nowplaying/beijing/"
        try:
            response = requests.get(url, headers=self.headers, timeout=20)
            response.raise_for_status()
            soup = BeautifulSoup(response.text, 'html.parser')
            
            items = soup.find_all("div", class_="list-item")
            
            for item in items[:20]:
                try:
                    title_elem = item.find("span", class_="title")
                    title = title_elem.text.strip() if title_elem else None
                    
                    link_tag = item.find("a", href=True)
                    href = link_tag.get("href", "") if link_tag else ""
                    douban_id_match = re.search(r'/subject/(\d+)/', href)
                    douban_id = douban_id_match.group(1) if douban_id_match else None
                    
                    pic_tag = item.find("img")
                    poster_url = pic_tag.get("src") if pic_tag else None
                    
                    if title and douban_id:
                        movies.append({
                            "maoyan_id": f"douban_{douban_id}",
                            "title": title,
                            "poster_url": poster_url,
                            "year": 2025,
                            "source": "douban",
                            "release_date": "即将上映"
                        })
                except Exception as e:
                    continue
            
            return movies
        except Exception as e:
            return []

    def get_douban_top250(self, start: int = 0, limit: int = 25) -> List[Dict]:
        movies = []
        url = f"https://movie.douban.com/top250?start={start}"
        try:
            response = requests.get(url, headers=self.headers, timeout=20)
            response.raise_for_status()
            soup = BeautifulSoup(response.text, 'html.parser')
            
            items = soup.find_all("div", class_="item")
            
            for item in items[:limit]:
                try:
                    info_div = item.find("div", class_="info")
                    if not info_div:
                        continue
                    
                    hd_tag = info_div.find("span", class_="title")
                    title = hd_tag.text if hd_tag else None
                    
                    link_tag = info_div.find("a")
                    href = link_tag.get("href", "") if link_tag else ""
                    douban_id_match = re.search(r'/subject/(\d+)/', href)
                    douban_id = douban_id_match.group(1) if douban_id_match else None
                    
                    pic_tag = item.find("img")
                    poster_url = pic_tag.get("src") if pic_tag else None
                    
                    rating_span = info_div.find("span", class_="rating_num")
                    rating = float(rating_span.text) if rating_span else None
                    
                    year_elem = None
                    for span in info_div.find_all("span", class_="pl"):
                        text = span.text.strip() if span.text else ""
                        if "年" in text:
                            next_sibling = span.next_sibling
                            if next_sibling:
                                year_text = str(next_sibling).strip().split("/")[0].strip()
                                year_match = re.search(r'(\d{4})', year_text)
                                if year_match:
                                    year_elem = int(year_match.group(1))
                            break
                    
                    director_elem = info_div.find("span", class_="pl")
                    director = None
                    actors_list = []
                    
                    all_pl_spans = info_div.find_all("span", class_="pl")
                    for i, span in enumerate(all_pl_spans):
                        text = span.text.strip() if span.text else ""
                        sibling = span.next_sibling
                        value = str(sibling).strip().rstrip("/") if sibling and str(sibling).strip() != "/" else ""
                        
                        if "导演" in text:
                            director = value.split("/")[0].strip() if value else None
                        elif "主演" in text:
                            actors_raw = value.split("/")
                            actors_list = [a.strip() for a in actors_raw[:5] if a.strip()]
                    
                    if title and douban_id:
                        movies.append({
                            "douban_id": douban_id,
                            "title": title,
                            "poster_url": poster_url,
                            "director": director,
                            "actors": ", ".join(actors_list) if actors_list else None,
                            "year": year_elem,
                            "douban_rating": rating,
                            "source": "douban"
                        })
                except Exception as e:
                    continue
            
            return movies
        except Exception as e:
            return []

    def get_movie_info(self, movie_id: str) -> Optional[Dict]:
        result = self.scrape_douban(movie_id)
        if result and result.get("title"):
            return result

        result = self.scrape_maoyan(movie_id)
        if result and result.get("title"):
            return result

        return None
