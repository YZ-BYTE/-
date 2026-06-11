from app.services.ai_query_parser import AIQueryParser


def test_query_parser_accepts_english_ai_output():
    parser = AIQueryParser()

    class FakeClient:
        def __init__(self):
            self.responses = self

        def create(self, **kwargs):
            class FakeResponse:
                output_text = """
                {
                  "intent": "movie_discovery",
                  "genres": ["thriller"],
                  "mood": ["uplifting"],
                  "exclude": [],
                  "themes": [],
                  "rewritten_query": "fast-paced uplifting thriller movies",
                  "understanding_summary": "The user wants fast-paced thriller movies with a lighter tone.",
                  "year_gte": null,
                  "year_lte": null,
                  "min_rating": 8.0,
                  "max_runtime": null,
                  "pace": "fast",
                  "sort_preference": "rating_desc",
                  "confidence": 0.92
                }
                """

            return FakeResponse()

    parser.client = FakeClient()
    parsed = parser.parse("fast paced uplifting thriller movies")

    assert parser.used_openai is True
    assert parsed.intent == "movie_discovery"
    assert parsed.genres == ["thriller"]
    assert parsed.mood == ["uplifting"]
    assert parsed.rewritten_query == "fast-paced uplifting thriller movies"
    assert parsed.understanding_summary == "The user wants fast-paced thriller movies with a lighter tone."
