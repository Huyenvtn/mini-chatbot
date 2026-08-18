from __future__ import annotations

import re
from typing import Any
from urllib.parse import urljoin, urlparse

from bs4 import BeautifulSoup
from markdownify import markdownify as html_to_md

REMOVE_TAGS = ("script", "style", "iframe", "nav", "footer", "header", "aside")
JUNK_CLASS_PATTERN = re.compile(r"(nav|footer|sidebar|breadcrumb|advert|cookie)", re.I)
ARTICLE_PATH_PATTERN = re.compile(r"/hc/[^/]+/articles/(\d+)-(.+)$")


def slug_from_url(html_url: str) -> str:
    match = ARTICLE_PATH_PATTERN.search(html_url)
    if match:
        article_id, title_slug = match.groups()
        safe_title = title_slug.lower().strip()
        safe_title = re.sub(r"[^a-z0-9]+", "-", safe_title).strip("-")
        return f"{article_id}-{safe_title}" if safe_title else str(article_id)

    path = urlparse(html_url).path.rstrip("/")
    fallback = path.split("/")[-1].lower()
    fallback = re.sub(r"[^a-z0-9]+", "-", fallback).strip("-")
    return fallback or "article"


def _normalize_links(soup: BeautifulSoup, base_url: str) -> None:
    for anchor in soup.find_all("a", href=True):
        href = anchor["href"].strip()
        if href.startswith("#") or href.startswith("mailto:"):
            continue
        anchor["href"] = urljoin(base_url, href)

    for img in soup.find_all("img", src=True):
        img["src"] = urljoin(base_url, img["src"])


def _remove_junk(soup: BeautifulSoup) -> None:
    for tag_name in REMOVE_TAGS:
        for tag in soup.find_all(tag_name):
            tag.decompose()

    for tag in soup.find_all(class_=JUNK_CLASS_PATTERN):
        tag.decompose()


def clean_html(html: str, base_url: str) -> str:
    soup = BeautifulSoup(html or "", "html.parser")
    _remove_junk(soup)
    _normalize_links(soup, base_url)
    return str(soup)


def article_to_markdown(article: dict[str, Any], base_url: str) -> str:
    title = article.get("title", "Untitled").strip()
    html_url = article.get("html_url", "")
    updated_at = article.get("updated_at", "")
    article_id = article.get("id", "")

    cleaned_html = clean_html(article.get("body", ""), base_url)
    body = html_to_md(
        cleaned_html,
        heading_style="ATX",
        bullets="-",
        strip=["span"],
    ).strip()

    # Collapse excessive blank lines from conversion.
    body = re.sub(r"\n{3,}", "\n\n", body)

    return (
        "---\n"
        f'title: "{title.replace(chr(34), chr(39))}"\n'
        f"url: {html_url}\n"
        f"article_id: {article_id}\n"
        f"updated_at: {updated_at}\n"
        "---\n\n"
        f"# {title}\n\n"
        f"Article URL: {html_url}\n\n"
        f"{body}\n"
    )
