import json
import math
import os
from hashlib import sha256
from pathlib import Path
from typing import Any, Optional

try:
    from openai import OpenAI
except ImportError:  # pragma: no cover - optional dependency during bootstrap
    OpenAI = None


PROMPTS_DIR = Path(__file__).resolve().parent.parent / "prompts"
DEFAULT_BASE_URL = os.getenv("OPENAI_BASE_URL", "").strip()
DEFAULT_EMBEDDING_BASE_URL = os.getenv("OPENAI_EMBEDDING_BASE_URL", DEFAULT_BASE_URL).strip()
DEFAULT_EMBEDDING_PATH = os.getenv("OPENAI_EMBEDDING_PATH", "/embeddings").strip() or "/embeddings"
DEFAULT_EMBEDDING_MODEL = os.getenv("OPENAI_EMBEDDING_MODEL", "doubao-embedding-vision")
DEFAULT_REASONING_MODEL = os.getenv("OPENAI_REASONING_MODEL", "doubao-seed-1.6")


def get_openai_client() -> Optional[Any]:
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key or OpenAI is None:
        return None
    client_kwargs = {"api_key": api_key}
    if DEFAULT_BASE_URL:
        client_kwargs["base_url"] = DEFAULT_BASE_URL
    return OpenAI(**client_kwargs)


def get_embedding_client() -> Optional[Any]:
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key or OpenAI is None:
        return None
    client_kwargs = {"api_key": api_key}
    if DEFAULT_EMBEDDING_BASE_URL:
        client_kwargs["base_url"] = DEFAULT_EMBEDDING_BASE_URL
    return OpenAI(**client_kwargs)


def load_prompt(name: str, fallback: str) -> str:
    path = PROMPTS_DIR / name
    if path.exists():
        return path.read_text(encoding="utf-8").strip()
    return fallback


def clamp(value: float, min_value: float = 0.0, max_value: float = 1.0) -> float:
    return max(min_value, min(max_value, value))


def cosine_similarity(left: list[float], right: list[float]) -> float:
    if not left or not right or len(left) != len(right):
        return 0.0

    dot = sum(l * r for l, r in zip(left, right))
    left_norm = math.sqrt(sum(l * l for l in left))
    right_norm = math.sqrt(sum(r * r for r in right))
    if left_norm == 0 or right_norm == 0:
        return 0.0
    return clamp((dot / (left_norm * right_norm) + 1) / 2)


def deterministic_embedding(text: str, dimensions: int = 64) -> list[float]:
    normalized = text.strip().lower() or "empty"
    values: list[float] = []
    salt = 0
    while len(values) < dimensions:
        digest = sha256(f"{salt}:{normalized}".encode("utf-8")).digest()
        for index in range(0, len(digest), 4):
            chunk = digest[index:index + 4]
            if len(chunk) < 4:
                continue
            number = int.from_bytes(chunk, "big", signed=False)
            values.append((number / 4294967295.0) * 2 - 1)
            if len(values) >= dimensions:
                break
        salt += 1
    return values


def safe_json_loads(value: str, default):
    try:
        return json.loads(value)
    except (TypeError, ValueError, json.JSONDecodeError):
        return default
