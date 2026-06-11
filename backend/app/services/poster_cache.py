import hashlib
import os
import re
from pathlib import Path
from typing import Optional

import requests


class PosterCacheService:
    def __init__(self):
        root_dir = Path(__file__).resolve().parents[2]
        configured_dir = os.getenv("POSTER_CACHE_DIR")
        self.poster_dir = Path(configured_dir) if configured_dir else root_dir / "static" / "posters"
        self.poster_dir.mkdir(parents=True, exist_ok=True)

    def cache_poster(self, poster_url: Optional[str], cache_key: Optional[str] = None) -> Optional[str]:
        if not poster_url:
            return None
        if poster_url.startswith("/static/posters/"):
            return poster_url

        extension = self._detect_extension(poster_url)
        filename_key = self._normalize_key(cache_key or poster_url)
        file_name = f"{filename_key}{extension}"
        file_path = self.poster_dir / file_name
        relative_path = f"/static/posters/{file_name}"

        if file_path.exists() and file_path.stat().st_size > 0:
            return relative_path

        try:
            response = requests.get(
                poster_url,
                timeout=20,
                headers=self._build_headers(poster_url),
                allow_redirects=True,
            )
            response.raise_for_status()
        except requests.RequestException:
            return None

        if not response.headers.get("Content-Type", "").startswith("image/"):
            return None

        actual_extension = self._extension_from_content_type(response.headers.get("Content-Type")) or extension
        if actual_extension != extension:
            file_name = f"{filename_key}{actual_extension}"
            file_path = self.poster_dir / file_name
            relative_path = f"/static/posters/{file_name}"
            if file_path.exists() and file_path.stat().st_size > 0:
                return relative_path

        file_path.write_bytes(response.content)
        return relative_path

    def _build_headers(self, url: str) -> dict:
        headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36",
            "Accept": "image/avif,image/webp,image/apng,image/svg+xml,image/*,*/*;q=0.8",
            "Accept-Language": "zh-CN,zh;q=0.9,en;q=0.8",
        }
        if "doubanio.com" in url or "douban.com" in url:
            headers["Referer"] = "https://movie.douban.com/"
        elif "maoyan.com" in url or "pipi.cn" in url:
            headers["Referer"] = "https://maoyan.com/"
        return headers

    def _normalize_key(self, value: str) -> str:
        cleaned = re.sub(r"[^A-Za-z0-9._-]+", "-", value).strip("-")
        if cleaned:
            return cleaned[:120]
        return hashlib.md5(value.encode("utf-8")).hexdigest()

    def _detect_extension(self, url: str) -> str:
        lowered = url.lower()
        for ext in (".jpg", ".jpeg", ".png", ".webp", ".gif"):
            if ext in lowered:
                return ".jpg" if ext == ".jpeg" else ext
        return ".jpg"

    def _extension_from_content_type(self, content_type: Optional[str]) -> Optional[str]:
        mapping = {
            "image/jpeg": ".jpg",
            "image/jpg": ".jpg",
            "image/png": ".png",
            "image/webp": ".webp",
            "image/gif": ".gif",
        }
        return mapping.get((content_type or "").split(";")[0].strip().lower())
