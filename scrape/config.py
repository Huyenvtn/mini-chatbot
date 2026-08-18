from __future__ import annotations

import os
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ARTICLES_DIR = ROOT / "data" / "articles"
DEFAULT_ZENDESK_BASE_URL = "https://support.optisigns.com"


def load_dotenv() -> None:
    env_path = ROOT / ".env"
    if not env_path.exists():
        return
    for line in env_path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, _, value = line.partition("=")
        os.environ.setdefault(key.strip(), value.strip())


def zendesk_base_url() -> str:
    load_dotenv()
    return os.environ.get("ZENDESK_BASE_URL", DEFAULT_ZENDESK_BASE_URL).rstrip("/")
