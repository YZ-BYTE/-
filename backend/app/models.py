from sqlalchemy import Column, Integer, String, Float, DateTime, ForeignKey, Text, UniqueConstraint, JSON
from sqlalchemy.orm import relationship
from datetime import datetime
from app.database import Base

class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    email = Column(String(255), unique=True, index=True, nullable=False)
    username = Column(String(100), nullable=False)
    password_hash = Column(String(255), nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    ratings = relationship("Rating", back_populates="user")
    favorites = relationship("Favorite", back_populates="user", cascade="all, delete-orphan")
    watch_history = relationship("WatchHistory", back_populates="user", cascade="all, delete-orphan")
    search_logs = relationship("SearchLog", back_populates="user", cascade="all, delete-orphan")
    recommendation_logs = relationship("RecommendationLog", back_populates="user", cascade="all, delete-orphan")
    user_profile = relationship("UserProfile", back_populates="user", uselist=False, cascade="all, delete-orphan")

class Movie(Base):
    __tablename__ = "movies"

    id = Column(Integer, primary_key=True, index=True)
    douban_id = Column(String(100), unique=True, index=True)
    external_id = Column(String(100), index=True)
    title = Column(String(255), nullable=False)
    original_title = Column(String(255))
    poster_url = Column(String(500))
    local_poster_path = Column(String(500))
    playback_url = Column(String(500))
    playback_platform = Column(String(100))
    playback_status = Column(String(50), default="unavailable")
    overview = Column(Text)
    director = Column(String(255))
    actors = Column(String(1000))
    year = Column(Integer)
    douban_rating = Column(Float)
    source = Column(String(50))
    release_date = Column(String(50))
    country = Column(String(100))
    language = Column(String(100))
    runtime = Column(Integer)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    ratings = relationship("Rating", back_populates="movie")
    favorites = relationship("Favorite", back_populates="movie", cascade="all, delete-orphan")
    watch_history = relationship("WatchHistory", back_populates="movie", cascade="all, delete-orphan")
    embedding_record = relationship("MovieEmbedding", back_populates="movie", uselist=False, cascade="all, delete-orphan")
    source_recommendation_logs = relationship(
        "RecommendationLog",
        back_populates="source_movie",
        cascade="all, delete-orphan",
        foreign_keys="RecommendationLog.source_movie_id",
    )
    clicked_search_logs = relationship(
        "SearchLog",
        back_populates="selected_movie",
        cascade="all, delete-orphan",
        foreign_keys="SearchLog.selected_movie_id",
    )
    incoming_similarity_links = relationship(
        "MovieSimilarity",
        back_populates="movie",
        cascade="all, delete-orphan",
        foreign_keys="MovieSimilarity.movie_id",
    )
    outgoing_similarity_links = relationship(
        "MovieSimilarity",
        back_populates="similar_movie",
        cascade="all, delete-orphan",
        foreign_keys="MovieSimilarity.similar_movie_id",
    )

    @property
    def is_playable(self) -> bool:
        return bool(self.playback_url and (self.playback_status or "unavailable") == "ready")

class Rating(Base):
    __tablename__ = "ratings"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    movie_id = Column(Integer, ForeignKey("movies.id"), nullable=False)
    rating = Column(Integer, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    __table_args__ = (UniqueConstraint('user_id', 'movie_id', name='uix_user_movie'),)

    user = relationship("User", back_populates="ratings")
    movie = relationship("Movie", back_populates="ratings")


class Favorite(Base):
    __tablename__ = "favorites"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    movie_id = Column(Integer, ForeignKey("movies.id"), nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)

    __table_args__ = (UniqueConstraint("user_id", "movie_id", name="uix_favorite_user_movie"),)

    user = relationship("User", back_populates="favorites")
    movie = relationship("Movie", back_populates="favorites")


class WatchHistory(Base):
    __tablename__ = "watch_history"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    movie_id = Column(Integer, ForeignKey("movies.id"), nullable=False)
    action_type = Column(String(50), nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)

    user = relationship("User", back_populates="watch_history")
    movie = relationship("Movie", back_populates="watch_history")


class MovieEmbedding(Base):
    __tablename__ = "movie_embeddings"

    id = Column(Integer, primary_key=True, index=True)
    movie_id = Column(Integer, ForeignKey("movies.id"), nullable=False, unique=True)
    embedding = Column(JSON, nullable=False)
    content_text = Column(Text)
    content_version = Column(String(50), default="v1", nullable=False)
    model_name = Column(String(100), default="text-embedding-3-small", nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    movie = relationship("Movie", back_populates="embedding_record")


class UserProfile(Base):
    __tablename__ = "user_profiles"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, unique=True)
    top_genres_json = Column(JSON, default=list)
    top_countries_json = Column(JSON, default=list)
    preferred_year_range = Column(JSON, default=dict)
    preferred_runtime_range = Column(JSON, default=dict)
    preference_summary = Column(Text)
    profile_embedding = Column(JSON)
    profile_version = Column(String(50), default="v1", nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    user = relationship("User", back_populates="user_profile")


class SearchLog(Base):
    __tablename__ = "search_logs"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    query_text = Column(String(500), nullable=False)
    parsed_query_json = Column(JSON, default=dict)
    query_embedding = Column(JSON)
    result_count = Column(Integer, default=0, nullable=False)
    selected_movie_id = Column(Integer, ForeignKey("movies.id"))
    latency_ms = Column(Integer)
    created_at = Column(DateTime, default=datetime.utcnow)

    user = relationship("User", back_populates="search_logs")
    selected_movie = relationship("Movie", back_populates="clicked_search_logs", foreign_keys=[selected_movie_id])


class RecommendationLog(Base):
    __tablename__ = "recommendation_logs"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    scene = Column(String(50), nullable=False)
    source_movie_id = Column(Integer, ForeignKey("movies.id"))
    request_context_json = Column(JSON, default=dict)
    recommended_movie_ids_json = Column(JSON, default=list)
    clicked_movie_id = Column(Integer)
    feedback_action = Column(String(50))
    created_at = Column(DateTime, default=datetime.utcnow)

    user = relationship("User", back_populates="recommendation_logs")
    source_movie = relationship("Movie", back_populates="source_recommendation_logs", foreign_keys=[source_movie_id])


class MovieSimilarity(Base):
    __tablename__ = "movie_similarities"

    id = Column(Integer, primary_key=True, index=True)
    movie_id = Column(Integer, ForeignKey("movies.id"), nullable=False)
    similar_movie_id = Column(Integer, ForeignKey("movies.id"), nullable=False)
    score = Column(Float, nullable=False)
    source = Column(String(50), default="embedding", nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    __table_args__ = (UniqueConstraint("movie_id", "similar_movie_id", name="uix_movie_similarity_pair"),)

    movie = relationship("Movie", back_populates="incoming_similarity_links", foreign_keys=[movie_id])
    similar_movie = relationship("Movie", back_populates="outgoing_similarity_links", foreign_keys=[similar_movie_id])
