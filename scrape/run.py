from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from scrape.config import ARTICLES_DIR, zendesk_base_url
from scrape.fetch_articles import fetch_all_articles
from scrape.to_markdown import article_to_markdown, slug_from_url

MIN_ARTICLE_COUNT = 30


@dataclass
class ScrapeResult:
    total_fetched: int
    files_written: int
    output_dir: Path


def scrape_articles(
    output_dir: Path | None = None,
    min_count: int = MIN_ARTICLE_COUNT,
) -> ScrapeResult:
    base_url = zendesk_base_url()
    out = output_dir or ARTICLES_DIR
    out.mkdir(parents=True, exist_ok=True)

    articles = fetch_all_articles(base_url)
    if len(articles) < min_count:
        raise RuntimeError(
            f"Only fetched {len(articles)} articles; need at least {min_count}."
        )

    written = 0
    for article in articles:
        slug = slug_from_url(article.get("html_url", ""))
        markdown = article_to_markdown(article, base_url)
        (out / f"{slug}.md").write_text(markdown, encoding="utf-8")
        written += 1

    return ScrapeResult(
        total_fetched=len(articles),
        files_written=written,
        output_dir=out,
    )


def main() -> int:
    result = scrape_articles()
    print(f"Fetched: {result.total_fetched}")
    print(f"Written: {result.files_written} files -> {result.output_dir}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
