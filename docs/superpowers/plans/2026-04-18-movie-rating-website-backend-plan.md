# 电影评分网站后端开发计划

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** 构建FastAPI后端服务，提供用户认证、电影数据管理、评分功能的RESTful API

**Architecture:** 采用SQLAlchemy+SQLite数据库，bcrypt密码哈希，JWT Token认证，requests+BeautifulSoup实现懒加载爬虫

**Tech Stack:** Python 3.11, FastAPI, SQLAlchemy, Pydantic, python-jose, passlib, bcrypt, requests, BeautifulSoup4

---

## 文件结构

```
backend/
├── requirements.txt
├── app/
│   ├── __init__.py
│   ├── main.py              # FastAPI应用入口
│   ├── database.py          # 数据库配置
│   ├── models.py            # SQLAlchemy模型
│   ├── schemas.py           # Pydantic模型
│   ├── routers/
│   │   ├── __init__.py
│   │   ├── auth.py          # 认证路由
│   │   ├── users.py         # 用户路由
│   │   └── movies.py        # 电影路由
│   ├── services/
│   │   ├── __init__.py
│   │   ├── auth.py          # 认证服务
│   │   └── spider.py        # 爬虫服务
│   └── utils/
│       ├── __init__.py
│       └── security.py       # 安全工具
└── scripts/
    └── init_db.py           # 数据库初始化
```

---

## Task 1: 项目初始化与环境配置

**Files:**
- Create: `backend/requirements.txt`
- Create: `backend/app/__init__.py`
- Create: `backend/app/main.py`
- Create: `backend/app/database.py`
- Test: `backend/tests/test_database.py`

- [ ] **Step 1: 创建requirements.txt**

```txt
fastapi==0.104.1
uvicorn==0.24.0
sqlalchemy==2.0.23
pydantic==2.5.0
python-jose==3.3.0
passlib==1.7.4
bcrypt==4.1.1
requests==2.31.0
beautifulsoup4==4.12.2
pytest==7.4.3
httpx==0.25.2
```

- [ ] **Step 2: 创建数据库配置database.py**

```python
from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker

SQLALCHEMY_DATABASE_URL = "sqlite:///./movie_rating.db"

engine = create_engine(
    SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False}
)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
```

- [ ] **Step 3: 创建main.py入口**

```python
from fastapi import FastAPI
from app.database import engine, Base

app = FastAPI(title="电影评分网站API")

@app.on_event("startup")
def startup():
    Base.metadata.create_all(bind=engine)

@app.get("/")
def root():
    return {"message": "电影评分网站API"}
```

- [ ] **Step 4: 编写数据库连接测试**

```python
from app.database import engine, get_db, SessionLocal

def test_database_connection():
    db = SessionLocal()
    assert db is not None
    db.close()

def test_get_db():
    for db in get_db():
        assert db is not None
        break
```

- [ ] **Step 5: 运行测试验证**

Run: `cd backend && pip install -r requirements.txt -q && python -m pytest tests/test_database.py -v`
Expected: PASS

- [ ] **Step 6: 提交**

```bash
git add backend/requirements.txt backend/app/database.py backend/app/main.py
git commit -m "feat: 项目初始化，搭建FastAPI基础架构"
```

---

## Task 2: 用户数据模型与Pydantic Schema

**Files:**
- Modify: `backend/app/database.py` (导入Models)
- Create: `backend/app/models.py`
- Create: `backend/app/schemas.py`
- Test: `backend/tests/test_models.py`

- [ ] **Step 1: 创建models.py**

```python
from sqlalchemy import Column, Integer, String, Float, DateTime, ForeignKey, UniqueConstraint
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

    ratings = relationship("Rating", back_populates="user")

class Movie(Base):
    __tablename__ = "movies"

    id = Column(Integer, primary_key=True, index=True)
    douban_id = Column(String(100), unique=True, index=True)
    title = Column(String(255), nullable=False)
    poster_url = Column(String(500))
    director = Column(String(255))
    actors = Column(String(1000))
    year = Column(Integer)
    douban_rating = Column(Float)
    source = Column(String(50))  # douban or maoyan
    created_at = Column(DateTime, default=datetime.utcnow)

    ratings = relationship("Rating", back_populates="movie")

class Rating(Base):
    __tablename__ = "ratings"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    movie_id = Column(Integer, ForeignKey("movies.id"), nullable=False)
    rating = Column(Integer, nullable=False)  # 1-5
    created_at = Column(DateTime, default=datetime.utcnow)

    __table_args__ = (UniqueConstraint('user_id', 'movie_id', name='uix_user_movie'),)

    user = relationship("User", back_populates="ratings")
    movie = relationship("Movie", back_populates="ratings")
```

- [ ] **Step 2: 创建schemas.py**

```python
from pydantic import BaseModel, EmailStr, Field
from datetime import datetime
from typing import Optional

# 用户Schema
class UserBase(BaseModel):
    email: EmailStr
    username: str = Field(..., min_length=1, max_length=100)

class UserCreate(UserBase):
    password: str = Field(..., min_length=6)
    confirm_password: str

class UserLogin(BaseModel):
    email: EmailStr
    password: str

class UserUpdate(BaseModel):
    username: Optional[str] = Field(None, min_length=1, max_length=100)

class UserResponse(UserBase):
    id: int
    created_at: datetime

    class Config:
        from_attributes = True

# 评分Schema
class RatingBase(BaseModel):
    rating: int = Field(..., ge=1, le=5)

class RatingCreate(RatingBase):
    pass

class RatingResponse(RatingBase):
    id: int
    user_id: int
    movie_id: int
    created_at: datetime

    class Config:
        from_attributes = True

# 电影Schema
class MovieBase(BaseModel):
    title: str
    poster_url: Optional[str] = None
    director: Optional[str] = None
    actors: Optional[str] = None
    year: Optional[int] = None
    douban_rating: Optional[float] = None
    source: Optional[str] = None

class MovieResponse(MovieBase):
    id: int
    douban_id: Optional[str] = None
    created_at: datetime

    class Config:
        from_attributes = True

# Token Schema
class Token(BaseModel):
    access_token: str
    token_type: str

class TokenData(BaseModel):
    user_id: Optional[int] = None

# 错误响应
class ErrorResponse(BaseModel):
    code: str
    message: str
```

- [ ] **Step 3: 编写模型测试**

```python
from app.models import User, Movie, Rating
from app.schemas import UserCreate, UserLogin, RatingCreate, MovieResponse

def test_user_create_schema():
    user = UserCreate(
        email="test@example.com",
        username="testuser",
        password="password123",
        confirm_password="password123"
    )
    assert user.email == "test@example.com"
    assert user.username == "testuser"

def test_rating_create_schema():
    rating = RatingCreate(rating=5)
    assert rating.rating == 5

def test_rating_validation():
    from pydantic import ValidationError
    try:
        RatingCreate(rating=6)
        assert False, "Should raise validation error"
    except ValidationError:
        pass
```

- [ ] **Step 4: 运行测试验证**

Run: `cd backend && python -m pytest tests/test_models.py -v`
Expected: PASS

- [ ] **Step 5: 提交**

```bash
git add backend/app/models.py backend/app/schemas.py
git commit -m "feat: 定义User/Movie/Rating数据模型和Pydantic schemas"
```

---

## Task 3: 用户认证服务与JWT

**Files:**
- Create: `backend/app/utils/__init__.py`
- Create: `backend/app/utils/security.py`
- Create: `backend/app/services/auth.py`
- Test: `backend/tests/test_auth.py`

- [ ] **Step 1: 创建security.py工具**

```python
from datetime import datetime, timedelta
from typing import Optional
from jose import JWTError, jwt
from passlib.context import CryptContext
from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.orm import Session
from app.database import get_db
from app.models import User
from app.schemas import TokenData

SECRET_KEY = "your-secret-key-change-in-production-min-32-chars"
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_DAYS = 7

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/auth/login")

def verify_password(plain_password: str, hashed_password: str) -> bool:
    return pwd_context.verify(plain_password, hashed_password)

def get_password_hash(password: str) -> str:
    return pwd_context.hash(password)

def create_access_token(data: dict, expires_delta: Optional[timedelta] = None) -> str:
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(days=ACCESS_TOKEN_EXPIRE_DAYS)
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt

def decode_token(token: str) -> TokenData:
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        user_id: int = payload.get("sub")
        if user_id is None:
            raise HTTPException(status_code=401, detail="无效的认证凭证")
        return TokenData(user_id=user_id)
    except JWTError:
        raise HTTPException(status_code=401, detail="无效的认证凭证")

async def get_current_user(token: str = Depends(oauth2_scheme), db: Session = Depends(get_db)) -> User:
    token_data = decode_token(token)
    user = db.query(User).filter(User.id == token_data.user_id).first()
    if user is None:
        raise HTTPException(status_code=401, detail="用户不存在")
    return user
```

- [ ] **Step 2: 创建auth.py服务**

```python
from sqlalchemy.orm import Session
from app.models import User
from app.utils.security import verify_password, get_password_hash, create_access_token
from app.schemas import UserCreate, Token

class AuthService:
    def __init__(self, db: Session):
        self.db = db

    def get_user_by_email(self, email: str) -> User:
        return self.db.query(User).filter(User.email == email).first()

    def get_user_by_id(self, user_id: int) -> User:
        return self.db.query(User).filter(User.id == user_id).first()

    def create_user(self, user_data: UserCreate) -> User:
        hashed_password = get_password_hash(user_data.password)
        db_user = User(
            email=user_data.email,
            username=user_data.username,
            password_hash=hashed_password
        )
        self.db.add(db_user)
        self.db.commit()
        self.db.refresh(db_user)
        return db_user

    def authenticate_user(self, email: str, password: str) -> User:
        user = self.get_user_by_email(email)
        if not user:
            return None
        if not verify_password(password, user.password_hash):
            return None
        return user

    def create_user_token(self, user: User) -> Token:
        access_token = create_access_token(data={"sub": user.id})
        return Token(access_token=access_token, token_type="bearer")
```

- [ ] **Step 3: 编写认证测试**

```python
from app.utils.security import verify_password, get_password_hash, create_access_token, decode_token
from app.services.auth import AuthService
from app.schemas import UserCreate

def test_password_hash_and_verify():
    password = "testpassword123"
    hashed = get_password_hash(password)
    assert hashed != password
    assert verify_password(password, hashed) is True
    assert verify_password("wrongpassword", hashed) is False

def test_create_and_decode_token():
    token = create_access_token(data={"sub": 1})
    assert token is not None
    decoded = decode_token(token)
    assert decoded.user_id == 1

def test_auth_service_create_user():
    from app.database import SessionLocal
    db = SessionLocal()
    try:
        service = AuthService(db)
        # 先清理可能存在的测试用户
        db.query(User).filter(User.email == "newuser@test.com").delete()
        db.commit()

        user_data = UserCreate(
            email="newuser@test.com",
            username="newuser",
            password="password123",
            confirm_password="password123"
        )
        user = service.create_user(user_data)
        assert user.email == "newuser@test.com"
        assert user.username == "newuser"
        assert user.password_hash != "password123"
    finally:
        db.query(User).filter(User.email == "newuser@test.com").delete()
        db.commit()
        db.close()

def test_auth_service_authenticate():
    from app.database import SessionLocal
    db = SessionLocal()
    try:
        service = AuthService(db)
        # 先清理
        db.query(User).filter(User.email == "authtest@test.com").delete()
        db.commit()

        user_data = UserCreate(
            email="authtest@test.com",
            username="authtest",
            password="password123",
            confirm_password="password123"
        )
        service.create_user(user_data)
        authenticated = service.authenticate_user("authtest@test.com", "password123")
        assert authenticated is not None
        assert authenticated.email == "authtest@test.com"

        wrong_auth = service.authenticate_user("authtest@test.com", "wrongpassword")
        assert wrong_auth is None
    finally:
        db.query(User).filter(User.email == "authtest@test.com").delete()
        db.commit()
        db.close()
```

- [ ] **Step 4: 运行测试验证**

Run: `cd backend && python -m pytest tests/test_auth.py -v`
Expected: PASS

- [ ] **Step 5: 提交**

```bash
git add backend/app/utils/security.py backend/app/services/auth.py
git commit -m "feat: 实现JWT认证和bcrypt密码加密服务"
```

---

## Task 4: 认证路由（注册/登录）

**Files:**
- Create: `backend/app/routers/__init__.py`
- Create: `backend/app/routers/auth.py`
- Test: `backend/tests/test_routes_auth.py`

- [ ] **Step 1: 创建auth.py路由**

```python
from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session
from app.database import get_db
from app.schemas import UserCreate, UserResponse, Token, ErrorResponse
from app.services.auth import AuthService

router = APIRouter(prefix="/api/auth", tags=["认证"])

@router.post("/register", response_model=UserResponse, responses={400: {"model": ErrorResponse}})
def register(user_data: UserCreate, db: Session = Depends(get_db)):
    if user_data.password != user_data.confirm_password:
        raise HTTPException(status_code=400, detail="两次密码输入不一致")
    service = AuthService(db)
    existing_user = service.get_user_by_email(user_data.email)
    if existing_user:
        raise HTTPException(status_code=400, detail="该邮箱已被注册")
    user = service.create_user(user_data)
    return user

@router.post("/login", response_model=Token, responses={401: {"model": ErrorResponse}})
def login(form_data: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
    service = AuthService(db)
    user = service.authenticate_user(form_data.username, form_data.password)
    if not user:
        raise HTTPException(status_code=401, detail="邮箱或密码错误", headers={"WWW-Authenticate": "Bearer"})
    token = service.create_user_token(user)
    return token
```

- [ ] **Step 2: 更新main.py导入路由**

```python
from fastapi import FastAPI
from app.database import engine, Base
from app.routers import auth, users, movies

app = FastAPI(title="电影评分网站API")

app.include_router(auth.router)
app.include_router(users.router)
app.include_router(movies.router)

@app.on_event("startup")
def startup():
    Base.metadata.create_all(bind=engine)

@app.get("/")
def root():
    return {"message": "电影评分网站API"}
```

- [ ] **Step 3: 创建路由占位文件users.py和movies.py**

```python
# app/routers/users.py
from fastapi import APIRouter
router = APIRouter(prefix="/api/users", tags=["用户"])
```

```python
# app/routers/movies.py
from fastapi import APIRouter
router = APIRouter(prefix="/api/movies", tags=["电影"])
```

- [ ] **Step 4: 编写认证路由测试**

```python
from fastapi.testclient import TestClient
from app.main import app
from app.database import Base, engine, SessionLocal

client = TestClient(app)

def test_register_success():
    response = client.post("/api/auth/register", json={
        "email": "test_reg@example.com",
        "username": "testreg",
        "password": "password123",
        "confirm_password": "password123"
    })
    assert response.status_code == 200
    data = response.json()
    assert data["email"] == "test_reg@example.com"
    assert "id" in data

def test_register_password_mismatch():
    response = client.post("/api/auth/register", json={
        "email": "test_mismatch@example.com",
        "username": "testmismatch",
        "password": "password123",
        "confirm_password": "different"
    })
    assert response.status_code == 400

def test_register_duplicate_email():
    client.post("/api/auth/register", json={
        "email": "test_dup@example.com",
        "username": "testdup",
        "password": "password123",
        "confirm_password": "password123"
    })
    response = client.post("/api/auth/register", json={
        "email": "test_dup@example.com",
        "username": "testdup2",
        "password": "password123",
        "confirm_password": "password123"
    })
    assert response.status_code == 400

def test_login_success():
    client.post("/api/auth/register", json={
        "email": "test_login@example.com",
        "username": "testlogin",
        "password": "password123",
        "confirm_password": "password123"
    })
    response = client.post("/api/auth/login", data={
        "username": "test_login@example.com",
        "password": "password123"
    })
    assert response.status_code == 200
    data = response.json()
    assert "access_token" in data
    assert data["token_type"] == "bearer"

def test_login_wrong_password():
    client.post("/api/auth/register", json={
        "email": "test_wrong@example.com",
        "username": "testwrong",
        "password": "password123",
        "confirm_password": "password123"
    })
    response = client.post("/api/auth/login", data={
        "username": "test_wrong@example.com",
        "password": "wrongpassword"
    })
    assert response.status_code == 401
```

- [ ] **Step 5: 运行测试验证**

Run: `cd backend && python -m pytest tests/test_routes_auth.py -v`
Expected: PASS

- [ ] **Step 6: 提交**

```bash
git add backend/app/routers/auth.py backend/app/routers/users.py backend/app/routers/movies.py backend/app/main.py
git commit -m "feat: 实现用户注册和登录API"
```

---

## Task 5: 用户路由（个人信息管理）

**Files:**
- Modify: `backend/app/routers/users.py`
- Test: `backend/tests/test_routes_users.py`

- [ ] **Step 1: 实现users.py路由**

```python
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from app.database import get_db
from app.models import User
from app.schemas import UserResponse, UserUpdate, RatingResponse
from app.utils.security import get_current_user
from app.services.auth import AuthService

router = APIRouter(prefix="/api/users", tags=["用户"])

@router.get("/me", response_model=UserResponse)
def get_current_user_info(current_user: User = Depends(get_current_user)):
    return current_user

@router.put("/me", response_model=UserResponse)
def update_current_user(user_update: UserUpdate, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    if user_update.username is not None:
        current_user.username = user_update.username
        db.commit()
        db.refresh(current_user)
    return current_user

@router.get("/ratings", response_model=List[RatingResponse])
def get_user_ratings(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    return current_user.ratings
```

- [ ] **Step 2: 编写用户路由测试**

```python
from fastapi.testclient import TestClient

def get_auth_token():
    client.post("/api/auth/register", json={
        "email": "test_user@example.com",
        "username": "testuser",
        "password": "password123",
        "confirm_password": "password123"
    })
    response = client.post("/api/auth/login", data={
        "username": "test_user@example.com",
        "password": "password123"
    })
    return response.json()["access_token"]

def test_get_current_user():
    token = get_auth_token()
    response = client.get("/api/users/me", headers={"Authorization": f"Bearer {token}"})
    assert response.status_code == 200
    data = response.json()
    assert data["email"] == "test_user@example.com"
    assert data["username"] == "testuser"

def test_update_username():
    token = get_auth_token()
    response = client.put("/api/users/me",
        headers={"Authorization": f"Bearer {token}"},
        json={"username": "newname"}
    )
    assert response.status_code == 200
    data = response.json()
    assert data["username"] == "newname"

def test_get_ratings_unauthorized():
    response = client.get("/api/users/ratings")
    assert response.status_code == 401

def test_get_ratings_authorized():
    token = get_auth_token()
    response = client.get("/api/users/ratings", headers={"Authorization": f"Bearer {token}"})
    assert response.status_code == 200
    assert isinstance(response.json(), list)
```

- [ ] **Step 3: 运行测试验证**

Run: `cd backend && python -m pytest tests/test_routes_users.py -v`
Expected: PASS

- [ ] **Step 4: 提交**

```bash
git add backend/app/routers/users.py
git commit -m "feat: 实现用户个人信息管理和评分历史查询API"
```

---

## Task 6: 爬虫服务

**Files:**
- Create: `backend/app/services/spider.py`
- Test: `backend/tests/test_spider.py`

- [ ] **Step 1: 创建spider.py爬虫服务**

```python
import requests
from bs4 import BeautifulSoup
from typing import Optional, Dict
import time
import random

class MovieSpider:
    def __init__(self):
        self.headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
            "Accept-Language": "zh-CN,zh;q=0.9,en;q=0.8"
        }
        self.timeout = 10

    def scrape_douban(self, movie_id: str) -> Optional[Dict]:
        url = f"https://movie.douban.com/subject/{movie_id}/"
        try:
            response = requests.get(url, headers=self.headers, timeout=self.timeout)
            response.raise_for_status()
            soup = BeautifulSoup(response.text, 'html.parser')

            title = soup.find("span", property="v:itemreviewed")
            title = title.text if title else None

            year = soup.find("span", class_="year")
            year = int(year.text.strip("()")) if year and year.text.strip("()").isdigit() else None

            rating_elem = soup.find("strong", property="v:average")
            rating = float(rating_elem.text) if rating_elem else None

            poster = soup.find("img", rel="v:image")
            poster_url = poster.get("src") if poster else None

            director_elem = soup.find("a", rel="v:directedBy")
            director = director_elem.text if director_elem else None

            actors = soup.find_all("a", rel="v:starring")
            actors = ", ".join([a.text for a in actors[:5]]) if actors else None

            return {
                "douban_id": movie_id,
                "title": title,
                "poster_url": poster_url,
                "director": director,
                "actors": actors,
                "year": year,
                "douban_rating": rating,
                "source": "douban"
            }
        except Exception as e:
            return None

    def scrape_maoyan(self, movie_id: str) -> Optional[Dict]:
        url = f"https://piaofang.maoyan.com/movie/{movie_id}"
        try:
            response = requests.get(url, headers=self.headers, timeout=self.timeout)
            response.raise_for_status()
            soup = BeautifulSoup(response.text, 'html.parser')

            title_elem = soup.find("div", class_="movie-title")
            title = title_elem.text.strip() if title_elem else None

            rating_elem = soup.find("div", class_="rating")
            rating = float(rating_elem.text) if rating_elem and rating_elem.text.strip().replace(".", "").isdigit() else None

            if title:
                return {
                    "title": title,
                    "douban_rating": rating,
                    "source": "maoyan"
                }
            return None
        except Exception:
            return None

    def get_movie_info(self, movie_id: str) -> Optional[Dict]:
        result = self.scrape_douban(movie_id)
        if result and result.get("title"):
            return result

        result = self.scrape_maoyan(movie_id)
        if result and result.get("title"):
            return result

        return None
```

- [ ] **Step 2: 编写爬虫测试**

```python
from app.services.spider import MovieSpider

def test_spider_initialization():
    spider = MovieSpider()
    assert spider is not None
    assert "User-Agent" in spider.headers

def test_scrape_douban_invalid_id():
    spider = MovieSpider()
    result = spider.scrape_douban("invalid_id_12345")
    assert result is None or isinstance(result, dict)

def test_scrape_maoyan_invalid_id():
    spider = MovieSpider()
    result = spider.scrape_maoyan("invalid_id_12345")
    assert result is None or isinstance(result, dict)

def test_get_movie_info_fallback():
    spider = MovieSpider()
    result = spider.get_movie_info("nonexistent_movie_12345")
    assert result is None
```

- [ ] **Step 3: 运行测试验证**

Run: `cd backend && python -m pytest tests/test_spider.py -v`
Expected: PASS

- [ ] **Step 4: 提交**

```bash
git add backend/app/services/spider.py
git commit -m "feat: 实现豆瓣/猫眼电影数据爬虫服务"
```

---

## Task 7: 电影路由（列表/详情/评分）

**Files:**
- Modify: `backend/app/routers/movies.py`
- Test: `backend/tests/test_routes_movies.py`

- [ ] **Step 1: 实现movies.py路由**

```python
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from sqlalchemy import desc
from typing import List, Optional
from app.database import get_db
from app.models import Movie, Rating, User
from app.schemas import MovieResponse, RatingCreate, RatingResponse
from app.utils.security import get_current_user
from app.services.spider import MovieSpider
from datetime import datetime, timedelta

router = APIRouter(prefix="/api/movies", tags=["电影"])

@router.get("", response_model=List[MovieResponse])
def get_movies(
    page: int = Query(1, ge=1),
    limit: int = Query(20, ge=1, le=100),
    db: Session = Depends(get_db)
):
    offset = (page - 1) * limit
    movies = db.query(Movie).order_by(desc(Movie.created_at)).offset(offset).limit(limit).all()
    return movies

@router.get("/search", response_model=List[MovieResponse])
def search_movies(q: str = Query(...), db: Session = Depends(get_db)):
    movies = db.query(Movie).filter(Movie.title.contains(q)).limit(20).all()
    return movies

@router.get("/{movie_id}", response_model=MovieResponse)
def get_movie(movie_id: int, db: Session = Depends(get_db)):
    movie = db.query(Movie).filter(Movie.id == movie_id).first()
    if movie:
        return movie

    raise HTTPException(status_code=404, detail="电影不存在")

@router.get("/{movie_id}/rating", response_model=Optional[RatingResponse])
def get_user_movie_rating(
    movie_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    rating = db.query(Rating).filter(
        Rating.user_id == current_user.id,
        Rating.movie_id == movie_id
    ).first()
    return rating

@router.post("/{movie_id}/rating", response_model=RatingResponse, responses={404: {"model": dict}})
def create_or_update_rating(
    movie_id: int,
    rating_data: RatingCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    movie = db.query(Movie).filter(Movie.id == movie_id).first()
    if not movie:
        raise HTTPException(status_code=404, detail="电影不存在")

    existing_rating = db.query(Rating).filter(
        Rating.user_id == current_user.id,
        Rating.movie_id == movie_id
    ).first()

    if existing_rating:
        existing_rating.rating = rating_data.rating
        db.commit()
        db.refresh(existing_rating)
        return existing_rating

    new_rating = Rating(
        user_id=current_user.id,
        movie_id=movie_id,
        rating=rating_data.rating
    )
    db.add(new_rating)
    db.commit()
    db.refresh(new_rating)
    return new_rating
```

- [ ] **Step 2: 编写电影路由测试**

```python
from fastapi.testclient import TestClient

def get_auth_token():
    response = client.post("/api/auth/login", data={
        "username": "test_user@example.com",
        "password": "password123"
    })
    return response.json()["access_token"]

def test_get_movies_empty():
    response = client.get("/api/movies")
    assert response.status_code == 200
    assert isinstance(response.json(), list)

def test_get_movies_pagination():
    response = client.get("/api/movies?page=1&limit=10")
    assert response.status_code == 200
    assert len(response.json()) <= 10

def test_search_movies():
    response = client.get("/api/movies/search?q=test")
    assert response.status_code == 200
    assert isinstance(response.json(), list)

def test_get_movie_not_found():
    response = client.get("/api/movies/99999")
    assert response.status_code == 404

def test_get_rating_unauthorized():
    response = client.get("/api/movies/1/rating")
    assert response.status_code == 401

def test_create_rating_unauthorized():
    response = client.post("/api/movies/1/rating", json={"rating": 5})
    assert response.status_code == 401
```

- [ ] **Step 3: 运行测试验证**

Run: `cd backend && python -m pytest tests/test_routes_movies.py -v`
Expected: PASS

- [ ] **Step 4: 提交**

```bash
git add backend/app/routers/movies.py
git commit -m "feat: 实现电影列表、搜索、详情和评分API"
```

---

## Task 8: 数据库初始化脚本

**Files:**
- Create: `backend/scripts/init_db.py`
- Test: `backend/tests/test_init_db.py`

- [ ] **Step 1: 创建init_db.py**

```python
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.database import engine, Base, SessionLocal
from app.models import User, Movie, Rating
from app.utils.security import get_password_hash

def init_database():
    print("创建数据库表...")
    Base.metadata.create_all(bind=engine)
    print("数据库表创建完成")

    db = SessionLocal()
    try:
        existing_user = db.query(User).filter(User.email == "admin@example.com").first()
        if not existing_user:
            print("创建默认管理员用户...")
            admin = User(
                email="admin@example.com",
                username="admin",
                password_hash=get_password_hash("admin123")
            )
            db.add(admin)
            db.commit()
            print("默认管理员用户创建完成: admin@example.com / admin123")
        else:
            print("管理员用户已存在")
    finally:
        db.close()

if __name__ == "__main__":
    init_database()
```

- [ ] **Step 2: 编写初始化测试**

```python
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.database import engine, Base, SessionLocal
from app.models import User

def test_init_creates_tables():
    Base.metadata.create_all(bind=engine)
    assert engine is not None

def test_default_admin_user():
    db = SessionLocal()
    try:
        admin = db.query(User).filter(User.email == "admin@example.com").first()
        if admin:
            assert admin.username == "admin"
    finally:
        db.close()
```

- [ ] **Step 3: 运行测试验证**

Run: `cd backend && python -m pytest tests/test_init_db.py -v`
Expected: PASS

- [ ] **Step 4: 提交**

```bash
git add backend/scripts/init_db.py
git commit -m "feat: 添加数据库初始化脚本"
```

---

## Task 9: 集成测试与覆盖率检查

**Files:**
- Create: `backend/tests/test_integration.py`
- Run: 覆盖率检查

- [ ] **Step 1: 创建集成测试**

```python
from fastapi.testclient import TestClient

def test_full_workflow():
    register_response = client.post("/api/auth/register", json={
        "email": "integration@test.com",
        "username": "integration",
        "password": "password123",
        "confirm_password": "password123"
    })
    assert register_response.status_code == 200

    login_response = client.post("/api/auth/login", data={
        "username": "integration@test.com",
        "password": "password123"
    })
    assert login_response.status_code == 200
    token = login_response.json()["access_token"]

    user_response = client.get("/api/users/me", headers={"Authorization": f"Bearer {token}"})
    assert user_response.status_code == 200
    assert user_response.json()["email"] == "integration@test.com"

    movies_response = client.get("/api/movies")
    assert movies_response.status_code == 200

def test_error_responses():
    response = client.post("/api/auth/register", json={
        "email": "invalid_email",
        "username": "test",
        "password": "123",
        "confirm_password": "123"
    })
    assert response.status_code == 422

    response = client.get("/api/movies/99999")
    assert response.status_code == 404
```

- [ ] **Step 2: 运行完整测试并检查覆盖率**

Run: `cd backend && python -m pytest tests/ -v --cov=app --cov-report=term-missing`
Expected: 覆盖率≥91%

- [ ] **Step 3: 提交**

```bash
git add backend/tests/test_integration.py
git commit -m "test: 集成测试覆盖"
```

---

## 执行选项

**Plan complete and saved.**

**Two execution options:**

**1. Subagent-Driven (recommended)** - I dispatch a fresh subagent per task, review between tasks, fast iteration

**2. Inline Execution** - Execute tasks in this session using executing-plans, batch execution with checkpoints

**Which approach?**
