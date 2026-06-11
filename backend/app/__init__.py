import os
from pathlib import Path

from dotenv import load_dotenv


def _load_env() -> None:
    base_dir = Path(__file__).resolve().parent.parent
    env_path = os.getenv("APP_ENV_FILE") or str(base_dir / ".env")
    load_dotenv(env_path)


_load_env()
