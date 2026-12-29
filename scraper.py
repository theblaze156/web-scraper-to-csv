#!/usr/bin/env python3
"""Scrape all books from https://books.toscrape.com into CSV and JSON."""
import argparse
import csv
import json
import sys
import time
from urllib.parse import urljoin

import requests
from bs4 import BeautifulSoup

BASE_URL = "https://books.toscrape.com/"
RATING_WORDS = {"One": 1, "Two": 2, "Three": 3, "Four": 4, "Five": 5}
FIELDS = ["title", "price_gbp", "rating", "availability", "url"]


def fetch(session: requests.Session, url: str, retries: int = 3, timeout: float = 15) -> str:
    last_error: Exception | None = None
    for attempt in range(1, retries + 1):
        try:
            resp = session.get(url, timeout=timeout)
            resp.raise_for_status()
            resp.encoding = "utf-8"
            return resp.text
        except requests.RequestException as exc:
            last_error = exc
            print(f"Attempt {attempt}/{retries} failed for {url}: {exc}", file=sys.stderr)
            if attempt < retries:
                time.sleep(attempt)
    raise RuntimeError(f"Failed to fetch {url} after {retries} attempts") from last_error


def parse_book(article, page_url: str) -> dict:
    link = article.select_one("h3 a")
    price = article.select_one("p.price_color")
    rating_tag = article.select_one("p.star-rating")
    availability = article.select_one("p.instock.availability")
    if link is None or price is None or rating_tag is None or availability is None:
        raise ValueError(f"Unexpected book markup on {page_url}: {article}")

    rating_classes = [c for c in rating_tag.get("class", []) if c != "star-rating"]
    if len(rating_classes) != 1 or rating_classes[0] not in RATING_WORDS:
        raise ValueError(f"Unknown rating class {rating_classes} on {page_url}")

    price_text = price.get_text(strip=True).lstrip("£")
    return {
        "title": link["title"].strip(),
        "price_gbp": float(price_text),
        "rating": RATING_WORDS[rating_classes[0]],
        "availability": " ".join(availability.get_text().split()),
        "url": urljoin(page_url, link["href"]),
    }


def scrape(max_pages: int | None = None, delay: float = 0.2) -> tuple[list[dict], int]:
    books: list[dict] = []
    pages = 0
    url = BASE_URL
    with requests.Session() as session:
        session.headers["User-Agent"] = "py-scraper-demo/1.0 (+https://github.com/theblaze156)"
        while url:
            soup = BeautifulSoup(fetch(session, url), "html.parser")
            pages += 1
            articles = soup.select("article.product_pod")
            if not articles:
                raise ValueError(f"No books found on {url}")
            books.extend(parse_book(a, url) for a in articles)
            print(f"Page {pages}: {len(articles)} books ({url})")

            if max_pages is not None and pages >= max_pages:
                break
            next_link = soup.select_one("li.next a")
            url = urljoin(url, next_link["href"]) if next_link else None
            if url and delay:
                time.sleep(delay)
    return books, pages


def write_csv(books: list[dict], path: str) -> None:
    with open(path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=FIELDS)
        writer.writeheader()
        writer.writerows(books)


def write_json(books: list[dict], path: str) -> None:
    with open(path, "w", encoding="utf-8") as f:
        json.dump(books, f, ensure_ascii=False, indent=2)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--csv", default="data.csv", help="CSV output path (default: data.csv)")
    parser.add_argument("--json", default="data.json", help="JSON output path (default: data.json)")
    parser.add_argument("--max-pages", type=int, default=None, help="stop after N pages (default: all)")
    parser.add_argument("--delay", type=float, default=0.2, help="seconds between pages (default: 0.2)")
    args = parser.parse_args()

    books, pages = scrape(max_pages=args.max_pages, delay=args.delay)
    write_csv(books, args.csv)
    write_json(books, args.json)
    print(f"Done: {len(books)} books from {pages} pages -> {args.csv}, {args.json}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
