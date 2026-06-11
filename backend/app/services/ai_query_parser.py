import re

from app.schemas import ParsedQueryResponse
from app.services.ai_helpers import DEFAULT_REASONING_MODEL, get_openai_client, safe_json_loads


QUERY_PARSER_FALLBACK_PROMPT = """
You are a movie search query parser.
Convert the user's request into JSON only.

Required fields:
- intent: movie_discovery or similar_to_movie
- genres: array of strings
- mood: array of strings
- exclude: array of strings
- themes: array of strings
- rewritten_query: a short English query suitable for movie retrieval
- understanding_summary: one short English sentence summarizing the user's intent
- year_gte
- year_lte
- min_rating
- max_runtime
- pace: fast / slow / null
- sort_preference
- confidence: number from 0 to 1

Rules:
1. Return JSON only.
2. Keep the output in English.
3. If the user is vague, still produce the best possible rewritten_query.
4. If the request is too vague, say so clearly in understanding_summary.
""".strip()


class AIQueryParser:
    GENRE_KEYWORDS = {
        "sci-fi": ["sci-fi", "science fiction", "科幻"],
        "thriller": ["thriller", "悬疑", "惊悚"],
        "drama": ["drama", "剧情"],
        "comedy": ["comedy", "搞笑", "喜剧"],
        "animation": ["animation", "animated", "动画"],
        "crime": ["crime", "犯罪"],
        "romance": ["romance", "romantic", "爱情"],
        "action": ["action", "动作"],
        "adventure": ["adventure", "冒险"],
        "war": ["war", "战争"],
        "family": ["family", "家庭"],
        "horror": ["horror", "恐怖"],
    }
    MOOD_KEYWORDS = {
        "light": ["light", "easy", "轻松"],
        "healing": ["healing", "warm", "治愈"],
        "intense": ["intense", "紧张", "热血"],
        "dark": ["dark", "压抑", "黑暗"],
        "romantic": ["romantic", "浪漫"],
        "mind-bending": ["mind-bending", "烧脑"],
        "uplifting": ["uplifting", "不压抑", "positive"],
    }
    THEME_KEYWORDS = {
        "coming of age": ["coming of age", "成长"],
        "family bonds": ["family bonds", "亲情"],
        "friendship": ["friendship", "友情"],
        "loneliness": ["loneliness", "孤独"],
        "redemption": ["redemption", "救赎"],
        "fate": ["fate", "宿命"],
        "humanity": ["humanity", "人性"],
        "youth": ["youth", "青春"],
        "female growth": ["female growth", "女性成长"],
        "realism": ["realism", "现实"],
        "space": ["space", "太空"],
        "time": ["time", "时间"],
        "revenge": ["revenge", "复仇"],
        "detective": ["detective", "推理"],
    }

    def __init__(self):
        self.client = get_openai_client()
        self.prompt = QUERY_PARSER_FALLBACK_PROMPT
        self.model = DEFAULT_REASONING_MODEL
        self.used_openai = False

    def parse(self, query: str, use_openai: bool = True) -> ParsedQueryResponse:
        self.used_openai = False
        if use_openai and self.client:
            parsed = self._parse_with_openai(query)
            if parsed:
                self.used_openai = True
                return self._finalize(parsed, query)
        return self._finalize(self._parse_with_rules(query), query)

    def _parse_with_openai(self, query: str) -> ParsedQueryResponse | None:
        try:
            text = self._generate_with_responses(query)
            if not text:
                text = self._generate_with_chat_completions(query)
            payload = safe_json_loads(text, None)
            if not payload:
                return None
            return ParsedQueryResponse.model_validate(payload)
        except Exception:
            return None

    def _generate_with_responses(self, query: str) -> str:
        response = self.client.responses.create(
            model=self.model,
            input=[
                {"role": "system", "content": [{"type": "input_text", "text": self.prompt}]},
                {"role": "user", "content": [{"type": "input_text", "text": query}]},
            ],
            temperature=0,
            timeout=20,
        )
        return (response.output_text or "").strip()

    def _generate_with_chat_completions(self, query: str) -> str:
        response = self.client.chat.completions.create(
            model=self.model,
            messages=[
                {"role": "system", "content": self.prompt},
                {"role": "user", "content": query},
            ],
            temperature=0,
            timeout=20,
        )
        content = response.choices[0].message.content if response.choices else ""
        return (content or "").strip()

    def _parse_with_rules(self, query: str) -> ParsedQueryResponse:
        text = query.strip()
        normalized = text.lower()

        genres = [label for label, keywords in self.GENRE_KEYWORDS.items() if any(keyword in normalized or keyword in text for keyword in keywords)]
        moods = [label for label, keywords in self.MOOD_KEYWORDS.items() if any(keyword in normalized or keyword in text for keyword in keywords)]
        themes = [label for label, keywords in self.THEME_KEYWORDS.items() if any(keyword in normalized or keyword in text for keyword in keywords)]

        exclude = []
        if any(token in normalized for token in ["no ", "without ", "avoid "]) or any(token in text for token in ["不要", "不想看"]):
            for label, keywords in {
                "horror": ["horror", "恐怖"],
                "gore": ["gore", "血腥"],
                "dark": ["dark", "压抑", "黑暗"],
                "sad": ["sad", "悲伤"],
                "preachy": ["preachy", "说教"],
            }.items():
                if any(keyword in normalized or keyword in text for keyword in keywords):
                    exclude.append(label)

        pace = "fast" if any(token in normalized for token in ["fast-paced", "fast paced", "quick"]) or "节奏快" in text else ("slow" if any(token in normalized for token in ["slow-burn", "slow burn", "slow"]) or "慢节奏" in text else None)

        year_gte = None
        year_lte = None
        year_range_match = re.search(r"((?:19|20)\d{2})\s*[-/to至]\s*((?:19|20)\d{2})", normalized)
        year_after_match = re.search(r"after\s+((?:19|20)\d{2})", normalized) or re.search(r"((?:19|20)\d{2})年后", text)
        year_before_match = re.search(r"before\s+((?:19|20)\d{2})", normalized) or re.search(r"((?:19|20)\d{2})年前", text)
        if year_range_match:
            year_gte = int(year_range_match.group(1))
            year_lte = int(year_range_match.group(2))
        elif year_after_match:
            year_gte = int(year_after_match.group(1))
        elif year_before_match:
            year_lte = int(year_before_match.group(1))

        runtime_match = re.search(r"(\d{2,3})\s*(?:minutes|min)", normalized) or re.search(r"(\d{2,3})\s*分钟", text)
        max_runtime = int(runtime_match.group(1)) if runtime_match else None

        min_rating = None
        if "high rated" in normalized or "high-rated" in normalized or "高分" in text:
            min_rating = 8.0
        if "9/10" in normalized or "9+" in normalized or "9分" in text:
            min_rating = 9.0
        elif "8/10" in normalized or "8+" in normalized or "8分" in text:
            min_rating = 8.0

        intent = "similar_to_movie" if any(token in normalized for token in ["similar to", "like "]) or "类似" in text else "movie_discovery"

        confidence_parts = [
            bool(genres),
            bool(moods),
            bool(themes),
            bool(exclude),
            bool(year_gte or year_lte),
            bool(min_rating),
            bool(max_runtime),
            bool(pace),
        ]
        confidence = min(0.9, 0.3 + 0.1 * sum(confidence_parts))

        return ParsedQueryResponse(
            intent=intent,
            genres=genres,
            mood=moods,
            exclude=exclude,
            themes=themes,
            year_gte=year_gte,
            year_lte=year_lte,
            min_rating=min_rating,
            max_runtime=max_runtime,
            pace=pace,
            sort_preference="rating_desc" if min_rating else "hybrid",
            confidence=confidence,
        )

    def _finalize(self, parsed: ParsedQueryResponse, original_query: str) -> ParsedQueryResponse:
        cleaned_query = original_query.strip()
        parsed.genres = self._dedupe(parsed.genres)
        parsed.mood = self._dedupe(parsed.mood)
        parsed.exclude = self._dedupe(parsed.exclude)
        parsed.themes = self._dedupe(parsed.themes)

        parsed.rewritten_query = (parsed.rewritten_query or "").strip() or self._build_rewritten_query(parsed, cleaned_query)
        parsed.understanding_summary = (parsed.understanding_summary or "").strip() or self._build_summary(parsed, cleaned_query)
        if parsed.confidence <= 0:
            parsed.confidence = self._estimate_confidence(parsed, cleaned_query)
        return parsed

    @staticmethod
    def _dedupe(values: list[str]) -> list[str]:
        seen = set()
        result = []
        for value in values:
            normalized = value.strip()
            if not normalized or normalized in seen:
                continue
            seen.add(normalized)
            result.append(normalized)
        return result

    def _build_rewritten_query(self, parsed: ParsedQueryResponse, original_query: str) -> str:
        parts: list[str] = []
        if parsed.genres:
            parts.append(" ".join(parsed.genres))
        if parsed.mood:
            parts.append(" ".join(parsed.mood))
        if parsed.themes:
            parts.append(" ".join(parsed.themes))
        if parsed.pace == "fast":
            parts.append("fast-paced")
        elif parsed.pace == "slow":
            parts.append("slow-burn")
        if parsed.min_rating:
            parts.append(f"rated {parsed.min_rating:.0f}+")
        if parsed.year_gte and parsed.year_lte:
            parts.append(f"from {parsed.year_gte} to {parsed.year_lte}")
        elif parsed.year_gte:
            parts.append(f"after {parsed.year_gte}")
        elif parsed.year_lte:
            parts.append(f"before {parsed.year_lte}")
        if parsed.max_runtime:
            parts.append(f"under {parsed.max_runtime} minutes")
        if parsed.exclude:
            parts.append("excluding " + ", ".join(parsed.exclude))
        if not parts:
            return original_query
        return " ".join(parts)

    def _build_summary(self, parsed: ParsedQueryResponse, original_query: str) -> str:
        descriptors: list[str] = []
        if parsed.min_rating:
            descriptors.append(f"high-rated ({parsed.min_rating:.0f}+)")
        if parsed.genres:
            descriptors.append("genres: " + ", ".join(parsed.genres))
        if parsed.mood:
            descriptors.append("mood: " + ", ".join(parsed.mood))
        if parsed.themes:
            descriptors.append("themes: " + ", ".join(parsed.themes))
        if parsed.pace == "fast":
            descriptors.append("fast-paced")
        elif parsed.pace == "slow":
            descriptors.append("slow-burn")
        if parsed.year_gte and parsed.year_lte:
            descriptors.append(f"released between {parsed.year_gte} and {parsed.year_lte}")
        elif parsed.year_gte:
            descriptors.append(f"released after {parsed.year_gte}")
        elif parsed.year_lte:
            descriptors.append(f"released before {parsed.year_lte}")
        if parsed.max_runtime:
            descriptors.append(f"under {parsed.max_runtime} minutes")
        if parsed.exclude:
            descriptors.append("excluding " + ", ".join(parsed.exclude))
        if descriptors:
            return "AI interpreted the request as: " + "; ".join(descriptors)

        compact = original_query.replace("电影", "").strip()
        if len(compact) <= 4:
            return "The request is still too vague. Add genre, mood, era, or rating preferences."
        return f"AI kept the original request for retrieval: {original_query}"

    def _estimate_confidence(self, parsed: ParsedQueryResponse, original_query: str) -> float:
        signals = sum(
            1
            for item in [
                parsed.genres,
                parsed.mood,
                parsed.themes,
                parsed.exclude,
                parsed.year_gte,
                parsed.year_lte,
                parsed.min_rating,
                parsed.max_runtime,
                parsed.pace,
            ]
            if item
        )
        if signals == 0:
            return 0.2 if len(original_query.strip()) <= 4 else 0.35
        return min(0.95, 0.35 + signals * 0.08)
