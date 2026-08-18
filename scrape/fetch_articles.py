from __future__ import annotations

import time
from typing import Any

import requests

USER_AGENT = "mini-chatbot-scraper/1.0"
REQUEST_TIMEOUT = 30
PAGE_DELAY_SECONDS = 0.2


def fetch_all_articles(base_url: str) -> list[dict[str, Any]]:
    """Fetch all articles via Zendesk API."""
    session = requests.Session()
    session.headers.update({"User-Agent": USER_AGENT})

    url = f"{base_url}/api/v2/help_center/articles.json?per_page=100"
    articles: list[dict[str, Any]] = []

    while url:
        response = session.get(url, timeout=REQUEST_TIMEOUT)
        response.raise_for_status()
        payload = response.json()

        for article in payload.get("articles", []):
            if article.get("draft"):
                continue
            articles.append(article)

        url = payload.get("next_page")
        if url:
            time.sleep(PAGE_DELAY_SECONDS)

    return articles
