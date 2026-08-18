from __future__ import annotations

import os
from pathlib import Path

from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parent.parent
ARTICLES_DIR = ROOT / "data" / "articles"
STATE_PATH = ROOT / "data" / "state.json"
LOGS_DIR = ROOT / "logs"
DEFAULT_ZENDESK_BASE_URL = "https://support.optisigns.com"


def _ensure_env_loaded() -> None:
    load_dotenv(ROOT / ".env")


def zendesk_base_url() -> str:
    _ensure_env_loaded()
    return os.environ.get("ZENDESK_BASE_URL", DEFAULT_ZENDESK_BASE_URL).rstrip("/")


def openai_api_key() -> str:
    _ensure_env_loaded()
    key = os.environ.get("OPENAI_API_KEY", "")
    if not key or key.startswith("sk-your-"):
        raise RuntimeError("OPENAI_API_KEY not set in .env")
    return key


def vector_store_id() -> str | None:
    _ensure_env_loaded()
    value = os.environ.get("VECTOR_STORE_ID", "").strip()
    if not value or value == "vs_xxx":
        return None
    return value
