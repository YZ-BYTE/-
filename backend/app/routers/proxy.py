from fastapi import APIRouter, Query
from fastapi.responses import Response
import requests

router = APIRouter(prefix="/api/proxy", tags=["代理"])


@router.get("/image")
def proxy_image(url: str = Query(...)):
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
        "Accept": "image/avif,image/webp,image/apng,image/svg+xml,image/*,*/*;q=0.8",
        "Accept-Language": "zh-CN,zh;q=0.9,en;q=0.8",
    }

    if "doubanio.com" in url or "douban.com" in url:
        headers["Referer"] = "https://movie.douban.com/"
    elif "maoyan.com" in url or "pipi.cn" in url:
        headers["Referer"] = "https://maoyan.com/"

    response = requests.get(url, timeout=10, headers=headers, allow_redirects=True)
    if response.status_code != 200:
        return Response(
            content=f"Failed to fetch image, status: {response.status_code}".encode(),
            media_type="text/plain",
            status_code=400,
        )

    content_type = response.headers.get("Content-Type", "image/jpeg")
    return Response(content=response.content, media_type=content_type)
