from collections import Counter

from sqlalchemy.orm import Session

from app.models import Favorite, Movie, Rating, User, UserProfile, WatchHistory


class UserProfileService:
    def __init__(self, db: Session):
        self.db = db

    def build_profile(self, user: User) -> UserProfile:
        rated_movies = (
            self.db.query(Movie, Rating.rating)
            .join(Rating, Rating.movie_id == Movie.id)
            .filter(Rating.user_id == user.id)
            .all()
        )
        favorite_movies = (
            self.db.query(Movie)
            .join(Favorite, Favorite.movie_id == Movie.id)
            .filter(Favorite.user_id == user.id)
            .all()
        )
        history_movies = (
            self.db.query(Movie)
            .join(WatchHistory, WatchHistory.movie_id == Movie.id)
            .filter(WatchHistory.user_id == user.id)
            .all()
        )

        title_signals = Counter()
        country_signals = Counter()
        years = []
        runtimes = []

        for movie, rating in rated_movies:
            weight = max(rating, 1)
            self._accumulate_movie(movie, weight, title_signals, country_signals, years, runtimes)
        for movie in favorite_movies:
            self._accumulate_movie(movie, 3, title_signals, country_signals, years, runtimes)
        for movie in history_movies:
            self._accumulate_movie(movie, 1, title_signals, country_signals, years, runtimes)

        profile = self.db.query(UserProfile).filter(UserProfile.user_id == user.id).first()
        if not profile:
            profile = UserProfile(user_id=user.id)
            self.db.add(profile)

        top_genres = [name for name, _ in title_signals.most_common(3)]
        top_countries = [name for name, _ in country_signals.most_common(3)]
        preferred_year_range = {
            "min": min(years) if years else None,
            "max": max(years) if years else None,
        }
        preferred_runtime_range = {
            "min": min(runtimes) if runtimes else None,
            "max": max(runtimes) if runtimes else None,
        }
        profile.top_genres_json = top_genres
        profile.top_countries_json = top_countries
        profile.preferred_year_range = preferred_year_range
        profile.preferred_runtime_range = preferred_runtime_range
        profile.preference_summary = self._build_summary(top_genres, top_countries, preferred_year_range)
        self.db.commit()
        self.db.refresh(profile)
        return profile

    def get_or_build_profile(self, user: User) -> UserProfile:
        profile = self.db.query(UserProfile).filter(UserProfile.user_id == user.id).first()
        if profile:
            return profile
        return self.build_profile(user)

    @staticmethod
    def _accumulate_movie(movie, weight, title_signals, country_signals, years, runtimes):
        source_text = " ".join(filter(None, [movie.title, movie.original_title, movie.overview or ""]))
        for tag in ["科幻", "悬疑", "剧情", "喜剧", "动作", "犯罪", "爱情", "动画", "冒险", "家庭"]:
            if tag in source_text:
                title_signals[tag] += weight
        if movie.country:
            country_signals[movie.country] += weight
        if movie.year:
            years.append(movie.year)
        if movie.runtime:
            runtimes.append(movie.runtime)

    @staticmethod
    def _build_summary(top_genres, top_countries, preferred_year_range):
        genres = "、".join(top_genres) if top_genres else "类型尚不稳定"
        countries = "、".join(top_countries) if top_countries else "地区偏好尚不明显"
        year_text = ""
        if preferred_year_range.get("min") and preferred_year_range.get("max"):
            year_text = f"，主要集中在 {preferred_year_range['min']}-{preferred_year_range['max']} 年"
        return f"你更偏好 {genres} 题材，常看 {countries} 的作品{year_text}。"
