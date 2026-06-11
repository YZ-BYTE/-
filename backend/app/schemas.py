from pydantic import BaseModel, EmailStr, Field, ConfigDict, model_validator
from datetime import datetime
from typing import Any, Optional

class UserBase(BaseModel):
    email: EmailStr
    username: str = Field(..., min_length=1, max_length=100)

class UserCreate(UserBase):
    password: str = Field(..., min_length=8, max_length=128)
    confirm_password: str

    @model_validator(mode="after")
    def validate_passwords(self):
        if self.password != self.confirm_password:
            raise ValueError("两次密码输入不一致")
        return self

class UserLogin(BaseModel):
    email: EmailStr
    password: str

class UserUpdate(BaseModel):
    username: Optional[str] = Field(None, min_length=1, max_length=100)

class UserResponse(UserBase):
    id: int
    created_at: datetime
    updated_at: Optional[datetime] = None

    model_config = ConfigDict(from_attributes=True)

class RatingBase(BaseModel):
    rating: int = Field(..., ge=1, le=5)

class RatingCreate(RatingBase):
    pass

class RatingResponse(RatingBase):
    id: int
    user_id: int
    movie_id: int
    created_at: datetime
    updated_at: Optional[datetime] = None

    model_config = ConfigDict(from_attributes=True)

class MovieBase(BaseModel):
    title: str
    original_title: Optional[str] = None
    poster_url: Optional[str] = None
    local_poster_path: Optional[str] = None
    playback_url: Optional[str] = None
    playback_platform: Optional[str] = None
    playback_status: Optional[str] = "unavailable"
    is_playable: bool = False
    overview: Optional[str] = None
    director: Optional[str] = None
    actors: Optional[str] = None
    year: Optional[int] = None
    douban_rating: Optional[float] = None
    source: Optional[str] = None
    release_date: Optional[str] = None
    country: Optional[str] = None
    language: Optional[str] = None
    runtime: Optional[int] = None

class MovieResponse(MovieBase):
    id: int
    douban_id: Optional[str] = None
    external_id: Optional[str] = None
    created_at: datetime
    updated_at: Optional[datetime] = None

    model_config = ConfigDict(from_attributes=True)


class MovieSummary(MovieResponse):
    pass


class AISearchMovieSummary(MovieBase):
    id: Optional[int] = None
    douban_id: Optional[str] = None
    external_id: Optional[str] = None
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None

    model_config = ConfigDict(from_attributes=True)


class RatingWithMovieResponse(RatingResponse):
    movie: MovieSummary

    model_config = ConfigDict(from_attributes=True)


class FavoriteResponse(BaseModel):
    id: int
    movie_id: int
    created_at: datetime
    movie: MovieSummary

    model_config = ConfigDict(from_attributes=True)


class WatchHistoryResponse(BaseModel):
    id: int
    movie_id: int
    action_type: str
    created_at: datetime
    movie: MovieSummary

    model_config = ConfigDict(from_attributes=True)


class HistoryCreate(BaseModel):
    movie_id: int


class SearchHistoryCreate(BaseModel):
    movie_id: int


class PageMeta(BaseModel):
    page: int
    limit: int
    total: int


class PageResponse(BaseModel):
    items: list[Any]
    meta: PageMeta


class ApiResponse(BaseModel):
    code: str = "OK"
    message: str = "success"
    data: Any = None


class FavoriteStatusResponse(BaseModel):
    movie_id: int
    favorited: bool


class AIQuerySearchRequest(BaseModel):
    query: str = Field(..., min_length=1, max_length=500)
    page: int = Field(1, ge=1)
    limit: int = Field(10, ge=1, le=20)


class ParsedQueryResponse(BaseModel):
    intent: str = "movie_discovery"
    genres: list[str] = Field(default_factory=list)
    mood: list[str] = Field(default_factory=list)
    exclude: list[str] = Field(default_factory=list)
    themes: list[str] = Field(default_factory=list)
    rewritten_query: str = ""
    understanding_summary: str = ""
    year_gte: Optional[int] = None
    year_lte: Optional[int] = None
    min_rating: Optional[float] = None
    max_runtime: Optional[int] = None
    pace: Optional[str] = None
    sort_preference: Optional[str] = None
    confidence: float = 0.0


class AISearchResultItem(BaseModel):
    movie: AISearchMovieSummary
    score: float
    reason: str


class AIQuerySearchResponse(BaseModel):
    query: str
    parsed_query: ParsedQueryResponse
    query_rewrite: str = ""
    query_summary: str = ""
    results: list[AISearchResultItem]
    meta: PageMeta
    openai_used: bool = False
    parsing_provider: str = "local"
    retrieval_provider: str = "local_lexical"
    retrieval_fallback_reason: Optional[str] = None


class UserProfileResponse(BaseModel):
    top_genres: list[str] = Field(default_factory=list)
    top_countries: list[str] = Field(default_factory=list)
    preferred_year_range: dict[str, int | None] = Field(default_factory=dict)
    preferred_runtime_range: dict[str, int | None] = Field(default_factory=dict)
    preference_summary: str = ""
    updated_at: Optional[datetime] = None


class RecommendationItemResponse(BaseModel):
    movie: MovieSummary
    score: float
    reason: str


class RecommendationListResponse(BaseModel):
    scene: str
    items: list[RecommendationItemResponse]

class Token(BaseModel):
    access_token: str
    token_type: str

class TokenData(BaseModel):
    user_id: Optional[int] = None

class ErrorResponse(BaseModel):
    code: str
    message: str
