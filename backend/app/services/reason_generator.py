import json

from app.models import Movie
from app.schemas import ParsedQueryResponse
from app.services.ai_helpers import DEFAULT_REASONING_MODEL, get_openai_client, load_prompt


RECOMMENDATION_REASON_FALLBACK_PROMPT = """
You are a movie recommendation explainer.
Given the parsed query, the user preference summary, and the movie metadata,
write one short English sentence explaining why the movie matches.
Be specific, concise, and factual. Do not invent details.
""".strip()


class ReasonGenerator:
    def __init__(self):
        self.client = get_openai_client()
        self.model = DEFAULT_REASONING_MODEL
        self.prompt = load_prompt("recommendation_reason.txt", RECOMMENDATION_REASON_FALLBACK_PROMPT)
        self.used_openai = False

    def generate_reason(self, movie: Movie, parsed_query: ParsedQueryResponse, user_summary: str = "") -> str:
        if self.client:
            generated = self._generate_with_openai(movie, parsed_query, user_summary)
            if generated:
                self.used_openai = True
                return generated
        return self._generate_with_rules(movie, parsed_query)

    def _generate_with_openai(self, movie: Movie, parsed_query: ParsedQueryResponse, user_summary: str) -> str | None:
        try:
            payload = (
                f"Parsed query: {json.dumps(parsed_query.model_dump(), ensure_ascii=False)}\n"
                f"User preference summary: {user_summary or 'None'}\n"
                f"Movie: title={movie.title}, year={movie.year}, rating={movie.douban_rating}, "
                f"director={movie.director}, overview={movie.overview or 'None'}"
            )
            response = self.client.responses.create(
                model=self.model,
                input=[
                    {"role": "system", "content": [{"type": "input_text", "text": self.prompt}]},
                    {"role": "user", "content": [{"type": "input_text", "text": payload}]},
                ],
                temperature=0.3,
                timeout=20,
            )
            text = (response.output_text or "").strip()
            return text or None
        except Exception:
            return None

    @staticmethod
    def _generate_with_rules(movie: Movie, parsed_query: ParsedQueryResponse) -> str:
        reasons = []
        if parsed_query.genres:
            reasons.append(f"It contains the {', '.join(parsed_query.genres)} elements you asked for")
        if parsed_query.min_rating and movie.douban_rating and movie.douban_rating >= parsed_query.min_rating:
            reasons.append(f"its rating reaches {movie.douban_rating:.1f}")
        if parsed_query.year_gte and movie.year and movie.year >= parsed_query.year_gte:
            reasons.append(f"it matches your preference for movies released after {parsed_query.year_gte}")
        if movie.overview:
            reasons.append("its subject matter and plot description are close to this search")
        if not reasons:
            reasons.append("its overall subject, reputation, and content are a reasonable match for this request")
        return ", ".join(reasons[:3]) + "."
