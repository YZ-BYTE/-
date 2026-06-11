import os
import threading
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from app.database import Base, SessionLocal, engine, ensure_schema
from app.models import Movie, User
from app.routers import admin_ai, ai, auth, favorites, history, movies, proxy, recommendations, users
from app.services.catalog import CatalogService

app = FastAPI(title="电影评分网站 API")


def get_cors_origins() -> list[str]:
    raw_origins = os.getenv("CORS_ORIGINS")
    if raw_origins:
        return [origin.strip() for origin in raw_origins.split(",") if origin.strip()]
    return [
        "http://localhost:3000",
        "http://localhost:3001",
        "http://localhost:3002",
        "http://localhost:5173",
    ]


app.add_middleware(
    CORSMiddleware,
    allow_origins=get_cors_origins(),
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router)
app.include_router(users.router)
app.include_router(movies.router)
app.include_router(favorites.router)
app.include_router(history.router)
app.include_router(ai.router)
app.include_router(recommendations.router)
app.include_router(admin_ai.router)
app.include_router(proxy.router)

static_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), "static")
os.makedirs(static_dir, exist_ok=True)
app.mount("/static", StaticFiles(directory=static_dir), name="static")


def preload_catalog_in_background():
    db = SessionLocal()
    try:
        CatalogService(db).preload_catalog()
    finally:
        db.close()


def should_preload_catalog(db) -> bool:
    has_movies = db.query(Movie.id).first() is not None
    if has_movies:
        return False

    has_users = db.query(User.id).first() is not None
    return not has_users


@app.on_event("startup")
def startup():
    Base.metadata.create_all(bind=engine)
    ensure_schema()

    db = SessionLocal()
    try:
        if should_preload_catalog(db):
            threading.Thread(target=preload_catalog_in_background, daemon=True).start()
    finally:
        db.close()


@app.get("/")
def root():
    return {"message": "电影评分网站 API"}
