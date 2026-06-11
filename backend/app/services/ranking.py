from app.models import Movie


class RankingService:
    @staticmethod
    def compute_quality_score(movie: Movie) -> float:
        rating_score = (movie.douban_rating or 0) / 10
        year_score = min(max(((movie.year or 2000) - 1980) / 60, 0), 1)
        return round(rating_score * 0.8 + year_score * 0.2, 4)

    @classmethod
    def merge_scores(
        cls,
        movie: Movie,
        vector_score: float,
        keyword_score: float,
        metadata_match_score: float,
        user_preference_score: float,
    ) -> float:
        quality_score = cls.compute_quality_score(movie)
        final_score = (
            0.35 * vector_score
            + 0.20 * keyword_score
            + 0.20 * metadata_match_score
            + 0.15 * user_preference_score
            + 0.10 * quality_score
        )
        return round(final_score, 4)
