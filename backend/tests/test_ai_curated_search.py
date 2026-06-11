from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool
from unittest.mock import patch
import time

from app.database import Base, get_db
from app.main import app
from app.models import Movie
from app.services.ai_curated_search import AICuratedMovieCandidate, AICuratedSearchService


SQLALCHEMY_DATABASE_URL = "sqlite:///:memory:"
engine = create_engine(
    SQLALCHEMY_DATABASE_URL,
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
client = TestClient(app)


def override_get_db():
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()


def setup_function():
    app.dependency_overrides[get_db] = override_get_db
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)
    db = TestingSessionLocal()
    try:
        db.add_all(
            [
                Movie(
                    title="Interstellar",
                    original_title="Interstellar",
                    director="Christopher Nolan",
                    year=2014,
                    douban_rating=9.4,
                    source="douban",
                ),
                Movie(
                    title="Love Story",
                    original_title="Love Story",
                    director="Arthur Hiller",
                    year=2010,
                    douban_rating=8.2,
                    source="douban",
                ),
                Movie(
                    title="The Deadly Sin",
                    original_title="The Deadly Sin",
                    director="Derek Yee",
                    actors="Deng Chao, Liu Yifei",
                    year=2012,
                    douban_rating=7.4,
                    source="douban",
                ),
            ]
        )
        db.commit()
    finally:
        db.close()


def teardown_function():
    app.dependency_overrides.clear()


def test_ai_search_returns_curated_local_match():
    candidates = [
        AICuratedMovieCandidate(
            title="Interstellar",
            year=2014,
            director="Christopher Nolan",
            reason="Matches the requested high-rated sci-fi direction.",
        )
    ]
    with patch("app.routers.ai.AICuratedSearchService.curate_movies", return_value=(candidates, True, None)), \
         patch("app.services.ai_query_parser.AIQueryParser._parse_with_openai", return_value=None) as mocked_parse_with_openai:
        response = client.post("/api/ai/search", json={"query": "high rated sci-fi", "page": 1, "limit": 5})

    assert response.status_code == 200
    payload = response.json()["data"]
    assert payload["meta"]["total"] == 1
    assert payload["results"][0]["movie"]["title"] == "Interstellar"
    assert payload["results"][0]["reason"] == "Matches the requested high-rated sci-fi direction."
    assert payload["retrieval_provider"] == "ai_curated"
    assert mocked_parse_with_openai.call_count == 0


def test_ai_search_backfills_remote_movie_when_local_match_missing():
    db = TestingSessionLocal()
    try:
        db.query(Movie).delete()
        db.commit()
    finally:
        db.close()

    candidates = [
        AICuratedMovieCandidate(
            title="Shutter Island",
            year=2010,
            director="Martin Scorsese",
            reason="Tense mystery pacing with strong atmosphere.",
        )
    ]
    remote_movies = [
        {
            "douban_id": "1292224",
            "title": "Shutter Island",
            "original_title": "Shutter Island",
            "director": "Martin Scorsese",
            "year": 2010,
            "overview": "mystery thriller",
            "source": "douban",
        }
    ]

    with patch("app.routers.ai.AICuratedSearchService.curate_movies", return_value=(candidates, True, None)), \
         patch("app.services.spider.MovieSpider.search_remote_movies", return_value=remote_movies), \
         patch("app.services.poster_cache.PosterCacheService.cache_poster", return_value=None):
        response = client.post("/api/ai/search", json={"query": "mystery thriller", "page": 1, "limit": 5})

    assert response.status_code == 200
    payload = response.json()["data"]
    assert payload["meta"]["total"] == 1
    assert payload["results"][0]["movie"]["title"] == "Shutter Island"
    assert payload["retrieval_provider"] == "ai_curated_remote_backfill"


def test_ai_search_displays_ai_movie_when_local_and_remote_miss():
    db = TestingSessionLocal()
    try:
        db.query(Movie).delete()
        db.commit()
    finally:
        db.close()

    candidates = [
        AICuratedMovieCandidate(
            title="AI Named Movie",
            year=2024,
            director="AI Director",
            reason="Returned directly by AI.",
        )
    ]

    with patch("app.routers.ai.AICuratedSearchService.curate_movies", return_value=(candidates, True, None)), \
         patch("app.services.spider.MovieSpider.search_remote_movies", return_value=[]):
        response = client.post("/api/ai/search", json={"query": "anything", "page": 1, "limit": 5})

    assert response.status_code == 200
    payload = response.json()["data"]
    assert payload["meta"]["total"] == 1
    assert payload["results"][0]["movie"]["id"] is None
    assert payload["results"][0]["movie"]["title"] == "AI Named Movie"
    assert payload["results"][0]["movie"]["year"] == 2024
    assert payload["results"][0]["movie"]["director"] == "AI Director"
    assert payload["results"][0]["reason"] == "Returned directly by AI."
    assert payload["retrieval_provider"] == "ai_curated_direct"


def test_ai_search_returns_empty_results_when_ai_output_is_invalid():
    with patch("app.routers.ai.AICuratedSearchService.curate_movies", return_value=([], False, "invalid_ai_response")):
        response = client.post("/api/ai/search", json={"query": "recommend anything", "page": 1, "limit": 5})

    assert response.status_code == 200
    payload = response.json()["data"]
    assert payload["results"] == []
    assert payload["meta"]["total"] == 0
    assert payload["retrieval_provider"] == "ai_curated_unavailable"
    assert payload["retrieval_fallback_reason"] == "invalid_ai_response"


def test_ai_search_does_not_replace_empty_ai_timeout_with_remote_results():
    db = TestingSessionLocal()
    try:
        db.query(Movie).delete()
        db.commit()
    finally:
        db.close()

    remote_movies = [
        {
            "douban_id": "1291543",
            "title": "The Mermaid",
            "original_title": "美人鱼",
            "director": "Stephen Chow",
            "actors": "Deng Chao",
            "year": 2016,
            "overview": "Chinese comedy starring Deng Chao.",
            "source": "douban",
        }
    ]

    with patch("app.routers.ai.AICuratedSearchService.curate_movies", return_value=([], True, "ai_timeout")), \
         patch("app.services.spider.MovieSpider.search_douban_movies", return_value=remote_movies) as mocked_search_douban_movies, \
         patch("app.services.spider.MovieSpider.search_remote_movies") as mocked_search_remote_movies, \
         patch("app.services.poster_cache.PosterCacheService.cache_poster", return_value=None):
        response = client.post("/api/ai/search", json={"query": "Deng Chao comedy movies", "page": 1, "limit": 5})

    assert response.status_code == 200
    payload = response.json()["data"]
    assert payload["meta"]["total"] == 0
    assert payload["results"] == []
    assert payload["retrieval_provider"] == "ai_curated_unavailable"
    assert payload["retrieval_fallback_reason"] == "ai_timeout"
    assert mocked_search_douban_movies.call_count == 0
    assert mocked_search_remote_movies.call_count == 0


def test_ai_search_does_not_use_local_matches_when_ai_returns_no_candidates():
    db = TestingSessionLocal()
    try:
        db.query(Movie).delete()
        db.add(
            Movie(
                title="Generic Comedy",
                overview="comedy jokes and light tone",
                year=2010,
                douban_rating=8.5,
                source="douban",
            )
        )
        db.commit()
    finally:
        db.close()

    remote_movies = [
        {
            "douban_id": "1291543",
            "title": "The Mermaid",
            "original_title": "美人鱼",
            "director": "Stephen Chow",
            "actors": "Deng Chao",
            "year": 2016,
            "overview": "Chinese comedy starring Deng Chao.",
            "source": "douban",
        }
    ]

    with patch("app.routers.ai.AICuratedSearchService.curate_movies", return_value=([], True, "ai_timeout")), \
         patch("app.services.spider.MovieSpider.search_douban_movies", return_value=remote_movies) as mocked_search_douban_movies, \
         patch("app.services.spider.MovieSpider.search_remote_movies") as mocked_search_remote_movies, \
         patch("app.services.poster_cache.PosterCacheService.cache_poster", return_value=None):
        response = client.post("/api/ai/search", json={"query": "Deng Chao comedy movies", "page": 1, "limit": 5})

    assert response.status_code == 200
    payload = response.json()["data"]
    assert payload["results"] == []
    assert payload["retrieval_provider"] == "ai_curated_unavailable"
    assert payload["retrieval_fallback_reason"] == "ai_timeout"
    assert mocked_search_douban_movies.call_count == 0
    assert mocked_search_remote_movies.call_count == 0


def test_ai_search_does_not_build_remote_keywords_when_ai_returns_no_candidates():
    db = TestingSessionLocal()
    try:
        db.query(Movie).delete()
        db.commit()
    finally:
        db.close()

    remote_movies = [
        {
            "douban_id": "1291543",
            "title": "美人鱼",
            "director": "周星驰",
            "actors": "邓超",
            "year": 2016,
            "overview": "邓超主演的喜剧电影。",
            "source": "douban",
        }
    ]

    searched_keywords = []

    def fake_search(keyword, limit=20):
        searched_keywords.append(keyword)
        if keyword == "邓超 喜剧":
            return remote_movies
        return []

    with patch("app.routers.ai.AICuratedSearchService.curate_movies", return_value=([], True, "ai_timeout")), \
         patch("app.services.spider.MovieSpider.search_douban_movies", side_effect=fake_search), \
         patch("app.services.poster_cache.PosterCacheService.cache_poster", return_value=None):
        response = client.post("/api/ai/search", json={"query": "邓超的喜剧电影", "page": 1, "limit": 5})

    assert response.status_code == 200
    payload = response.json()["data"]
    assert searched_keywords == []
    assert payload["results"] == []
    assert payload["retrieval_provider"] == "ai_curated_unavailable"


def test_curate_movies_retries_once_after_empty_array_response():
    db = TestingSessionLocal()
    try:
        service = AICuratedSearchService(db)

        class FakeResponse:
            def __init__(self, output_text):
                self.output_text = output_text

        class FakeClient:
            def __init__(self):
                self.responses = self
                self.calls = 0

            def create(self, **kwargs):
                self.calls += 1
                if self.calls == 1:
                    return FakeResponse("[]")
                return FakeResponse('[{"title":"The Mermaid","year":2016,"director":"Stephen Chow","reason":"funny"}]')

        service.client = FakeClient()
        candidates, openai_used, error = service.curate_movies("Deng Chao comedy movies")

        assert error is None
        assert openai_used is True
        assert len(candidates) == 1
        assert candidates[0].title == "The Mermaid"
        assert service.client.calls == 2
    finally:
        db.close()


def test_curated_prompt_requires_actor_only_queries_to_return_representative_works():
    db = TestingSessionLocal()
    try:
        service = AICuratedSearchService(db)

        assert "If the user only provides an actor name" in service.prompt
        assert "return representative movies involving that actor" in service.prompt
        assert "Do not return an empty array just because the query is short or broad" in service.prompt
    finally:
        db.close()


def test_curate_movies_falls_back_to_responses_after_empty_chat_output():
    db = TestingSessionLocal()
    try:
        service = AICuratedSearchService(db)

        class FakeChatCompletionsAPI:
            def __init__(self):
                self.calls = 0

            def create(self, **kwargs):
                self.calls += 1
                class FakeMessage:
                    content = "[]"

                class FakeChoice:
                    message = FakeMessage()

                class FakeResponse:
                    choices = [FakeChoice()]

                return FakeResponse()

        class FakeResponsesAPI:
            def __init__(self):
                self.calls = 0

            def create(self, **kwargs):
                self.calls += 1

                class FakeResponse:
                    output_text = '[{"title":"The Mermaid","year":2016,"director":"Stephen Chow","reason":"funny"}]'

                return FakeResponse()

        class FakeClient:
            def __init__(self):
                self.responses = FakeResponsesAPI()
                self.chat = type("FakeChatAPI", (), {"completions": FakeChatCompletionsAPI()})()

        service.client = FakeClient()

        candidates, openai_used, error = service.curate_movies("Deng Chao comedy movies")

        assert error is None
        assert openai_used is True
        assert len(candidates) == 1
        assert candidates[0].title == "The Mermaid"
        assert service.client.chat.completions.calls == 1
        assert service.client.responses.calls == 1
    finally:
        db.close()


def test_curate_movies_prefers_chat_completions_before_responses():
    db = TestingSessionLocal()
    try:
        service = AICuratedSearchService(db)

        class FakeResponsesAPI:
            def __init__(self):
                self.calls = 0

            def create(self, **kwargs):
                self.calls += 1
                raise AssertionError("responses.create should not be called first")

        class FakeChatCompletionsAPI:
            def __init__(self):
                self.calls = 0

            def create(self, **kwargs):
                self.calls += 1

                class FakeMessage:
                    content = '[{"title":"The Mermaid","year":2016,"director":"Stephen Chow","reason":"funny"}]'

                class FakeChoice:
                    message = FakeMessage()

                class FakeResponse:
                    choices = [FakeChoice()]

                return FakeResponse()

        class FakeClient:
            def __init__(self):
                self.responses = FakeResponsesAPI()
                self.chat = type("FakeChatAPI", (), {"completions": FakeChatCompletionsAPI()})()

        service.client = FakeClient()

        candidates, openai_used, error = service.curate_movies("Deng Chao comedy movies")

        assert error is None
        assert openai_used is True
        assert len(candidates) == 1
        assert candidates[0].title == "The Mermaid"
        assert service.client.chat.completions.calls == 1
        assert service.client.responses.calls == 0
    finally:
        db.close()


def test_curate_movies_disables_thinking_and_accepts_movies_object_payload():
    db = TestingSessionLocal()
    try:
        service = AICuratedSearchService(db)

        class FakeChatCompletionsAPI:
            def __init__(self):
                self.kwargs = None

            def create(self, **kwargs):
                self.kwargs = kwargs

                class FakeMessage:
                    content = (
                        '{"movies":[{"title":"The Mermaid","year":2016,'
                        '"director":"Stephen Chow","reason":"Deng Chao leads this comedy."}]}'
                    )

                class FakeChoice:
                    message = FakeMessage()

                class FakeResponse:
                    choices = [FakeChoice()]

                return FakeResponse()

        class FakeResponsesAPI:
            def create(self, **kwargs):
                raise AssertionError("responses.create should not be needed")

        class FakeClient:
            def __init__(self):
                self.chat = type("FakeChatAPI", (), {"completions": FakeChatCompletionsAPI()})()
                self.responses = FakeResponsesAPI()

        service.client = FakeClient()

        candidates, openai_used, error = service.curate_movies("Deng Chao comedy movies")

        kwargs = service.client.chat.completions.kwargs
        assert kwargs["extra_body"] == {"thinking": {"type": "disabled"}}
        assert kwargs["response_format"] == {"type": "json_object"}
        assert kwargs["max_tokens"] == 700
        assert error is None
        assert openai_used is True
        assert len(candidates) == 1
        assert candidates[0].title == "The Mermaid"
    finally:
        db.close()


def test_curate_movies_accepts_single_movie_object_payload():
    db = TestingSessionLocal()
    try:
        service = AICuratedSearchService(db)

        with patch.object(
            service,
            "_generate_candidate_payload",
            return_value=(
                '{"title":"The Breakup Guru","year":2014,'
                '"director":"Deng Chao, Yu Baimei","reason":"Deng Chao stars in this comedy."}'
            ),
        ):
            candidates, openai_used, error = service.curate_movies("Deng Chao comedy movies")

        assert error is None
        assert openai_used is True
        assert len(candidates) == 1
        assert candidates[0].title == "The Breakup Guru"
    finally:
        db.close()


def test_curate_movies_returns_ai_candidates_without_backend_filtering():
    db = TestingSessionLocal()
    try:
        service = AICuratedSearchService(db)
        candidates = [
            AICuratedMovieCandidate(
                title="The Deadly Sin",
                year=2012,
                director="Derek Yee",
                reason="Has Deng Chao.",
            ),
            AICuratedMovieCandidate(
                title="Interstellar",
                year=2014,
                director="Christopher Nolan",
                reason="Irrelevant high-rated movie.",
            ),
        ]

        returned = service.filter_candidates_by_query_constraints("Deng Chao comedy movies", candidates)

        assert len(returned) == 2
        assert returned[0].title == "The Deadly Sin"
        assert returned[1].title == "Interstellar"
    finally:
        db.close()


def test_resolve_candidate_prefers_title_match_even_when_director_differs():
    db = TestingSessionLocal()
    try:
        service = AICuratedSearchService(db)
        candidate = AICuratedMovieCandidate(
            title="The Deadly Sin",
            year=2012,
            director="Wrong Director",
            reason="Chosen by AI.",
        )

        movie, used_remote = service.resolve_candidate(candidate)

        assert movie is not None
        assert movie.title == "The Deadly Sin"
        assert used_remote is False
    finally:
        db.close()


def test_backfill_remote_movie_uses_first_title_match_from_ai_without_extra_validation():
    db = TestingSessionLocal()
    try:
        service = AICuratedSearchService(db)
        candidate = AICuratedMovieCandidate(
            title="The Mermaid",
            year=2016,
            director="Stephen Chow",
            reason="Chosen by AI.",
        )
        remote_movies = [
            {
                "douban_id": "1291543",
                "title": "The Mermaid",
                "original_title": "The Mermaid",
                "director": "Different Director",
                "year": 2014,
                "overview": "first exact title match",
                "source": "douban",
            },
            {
                "douban_id": "1291544",
                "title": "The Mermaid",
                "original_title": "The Mermaid",
                "director": "Stephen Chow",
                "year": 2016,
                "overview": "second exact title match",
                "source": "douban",
            },
        ]

        with patch.object(service.spider, "search_remote_movies", return_value=remote_movies), \
             patch.object(service.movie_sync, "upsert_movie", side_effect=lambda payload: payload):
            movie = service._backfill_remote_movie(candidate)

        assert movie is not None
        assert movie["douban_id"] == "1291543"
        assert movie["director"] == "Different Director"
        assert movie["year"] == 2014
    finally:
        db.close()


def test_curate_movies_preserves_english_reason_from_ai_output():
    db = TestingSessionLocal()
    try:
        service = AICuratedSearchService(db)

        class FakeClient:
            def __init__(self):
                self.responses = self

            def create(self, **kwargs):
                class FakeResponse:
                    output_text = (
                        '[{"title":"Interstellar","year":2014,"director":"Christopher Nolan",'
                        '"reason":"Fast-paced suspense with emotional stakes and strong ratings."}]'
                    )

                return FakeResponse()

        service.client = FakeClient()
        candidates, openai_used, error = service.curate_movies("fast paced uplifting thriller movies")

        assert error is None
        assert openai_used is True
        assert len(candidates) == 1
        assert candidates[0].reason == "Fast-paced suspense with emotional stakes and strong ratings."
    finally:
        db.close()


def test_curate_movies_returns_timeout_error_when_model_call_hangs():
    db = TestingSessionLocal()
    try:
        service = AICuratedSearchService(db)
        service.request_timeout_seconds = 0.05

        def slow_generate(query: str) -> str:
            time.sleep(0.2)
            return '[{"title":"The Mermaid","year":2016,"director":"Stephen Chow","reason":"funny"}]'

        with patch.object(service, "_generate_candidate_payload", side_effect=slow_generate):
            started_at = time.perf_counter()
            candidates, openai_used, error = service.curate_movies("Deng Chao comedy movies")
            elapsed = time.perf_counter() - started_at

        assert candidates == []
        assert openai_used is True
        assert error == "ai_timeout"
        assert elapsed < 0.15
    finally:
        db.close()
