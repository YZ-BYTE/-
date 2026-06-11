from __future__ import annotations

from typing import Callable, Optional

import re
import requests
from bs4 import BeautifulSoup


Extractor = Callable[[str], Optional[str]]


class OfficialPlaybackFinder:
    def __init__(self, timeout: int = 15):
        self.timeout = timeout
        self.headers = {
            "User-Agent": (
                "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36"
            )
        }
        self.platforms: list[tuple[str, str, dict[str, str], Extractor]] = [
            ("bilibili", "https://search.bilibili.com/bangumi", {"keyword": "{query}"}, self.extract_bilibili_playback_url),
            ("qq", "https://v.qq.com/x/search/", {"q": "{query}"}, self.extract_qq_playback_url),
            ("iqiyi", "https://so.iqiyi.com/so/", {"q": "{query}"}, self.extract_iqiyi_playback_url),
            ("youku", "https://so.youku.com/search_video/", {"q": "{query}"}, self.extract_youku_playback_url),
        ]

    @staticmethod
    def extract_bilibili_playback_url(html: str) -> Optional[str]:
        match = re.search(r'https?:\/\/www\.bilibili\.com\/bangumi\/play\/[A-Za-z0-9_/?=&.-]+', html)
        if match:
            return match.group(0)

        match = re.search(r'\/\/www\.bilibili\.com\/bangumi\/play\/[A-Za-z0-9_/?=&.-]+', html)
        if match:
            return f"https:{match.group(0)}"

        soup = BeautifulSoup(html, "html.parser")
        for link in soup.find_all("a", href=True):
            href = link.get("href", "").strip()
            normalized = OfficialPlaybackFinder._normalize_url(href, "https://www.bilibili.com")
            if "/bangumi/play/" in normalized:
                return normalized
        return None

    @staticmethod
    def extract_qq_playback_url(html: str) -> Optional[str]:
        soup = BeautifulSoup(html, "html.parser")
        for link in soup.find_all("a", href=True):
            href = link.get("href", "").strip()
            if "v.qq.com/x/cover/" in href:
                return href
        return None

    @staticmethod
    def extract_iqiyi_playback_url(html: str) -> Optional[str]:
        soup = BeautifulSoup(html, "html.parser")
        for link in soup.find_all("a", href=True):
            href = link.get("href", "").strip()
            if "www.iqiyi.com/v_" in href:
                return href
        return None

    @staticmethod
    def extract_youku_playback_url(html: str) -> Optional[str]:
        soup = BeautifulSoup(html, "html.parser")
        for link in soup.find_all("a", href=True):
            href = link.get("href", "").strip()
            if "v.youku.com/v_show/" in href:
                return href
        return None

    @staticmethod
    def _normalize_url(url: str, origin: str) -> str:
        if not url:
            return ""
        if url.startswith("//"):
            return f"https:{url}"
        if url.startswith("/"):
            return f"{origin}{url}"
        return url

    def find_playback_link(self, title: str, original_title: str | None = None) -> Optional[dict]:
        queries = [item.strip() for item in [title, original_title] if item and item.strip()]
        if not queries:
            return None

        for query in queries:
            for platform, url, params_template, extractor in self.platforms:
                params = {key: value.format(query=query) for key, value in params_template.items()}
                try:
                    response = requests.get(url, params=params, headers=self.headers, timeout=self.timeout)
                    response.raise_for_status()
                except requests.RequestException:
                    continue

                playback_url = extractor(response.text)
                if playback_url:
                    return {
                        "playback_url": playback_url,
                        "playback_platform": platform,
                        "playback_status": "ready",
                    }
        return None
