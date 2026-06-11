from app.services.playback_finder import OfficialPlaybackFinder


def test_extract_bilibili_playback_url_returns_first_bangumi_result():
    html = """
    <html>
      <body>
        <a href="//www.bilibili.com/bangumi/play/ss28586?from=search">Result 1</a>
        <a href="//www.bilibili.com/video/BV1xx">Video</a>
      </body>
    </html>
    """

    url = OfficialPlaybackFinder.extract_bilibili_playback_url(html)

    assert url == "https://www.bilibili.com/bangumi/play/ss28586?from=search"


def test_extract_bilibili_playback_url_returns_none_when_no_bangumi_result():
    html = """
    <html>
      <body>
        <a href="//www.bilibili.com/video/BV1xx">Video</a>
      </body>
    </html>
    """

    url = OfficialPlaybackFinder.extract_bilibili_playback_url(html)

    assert url is None


def test_extract_qq_playback_url_returns_cover_page():
    html = """
    <html>
      <body>
        <a href="https://v.qq.com/x/cover/mzc00200abc1234.html">Result 1</a>
      </body>
    </html>
    """

    url = OfficialPlaybackFinder.extract_qq_playback_url(html)

    assert url == "https://v.qq.com/x/cover/mzc00200abc1234.html"
