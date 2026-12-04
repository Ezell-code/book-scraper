"""Scrape book titles, prices, ratings and stock from books.toscrape.com
(a website made for practising web scraping) and save them to a CSV file.

Usage:
    python scrape_books.py              # first 3 pages -> books.csv
    python scrape_books.py --pages 50   # all 50 pages
"""

import argparse
import csv
import time
from html.parser import HTMLParser
from urllib.parse import urljoin
from urllib.request import Request, urlopen

START_URL = "https://books.toscrape.com/catalogue/page-1.html"
RATINGS = {"One": 1, "Two": 2, "Three": 3, "Four": 4, "Five": 5}


class BookPageParser(HTMLParser):
    """Collects the books on one catalogue page and the link to the next page."""

    def __init__(self):
        super().__init__()
        self.books = []
        self.next_href = None
        self._book = None
        self._field = None
        self._in_next = False

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        classes = (attrs.get("class") or "").split()

        if tag == "article" and "product_pod" in classes:
            self._book = {"title": "", "price": "", "rating": 0, "in_stock": False, "url": ""}
        elif self._book is not None:
            if tag == "p" and "star-rating" in classes:
                word = next((c for c in classes if c in RATINGS), None)
                self._book["rating"] = RATINGS.get(word, 0)
            elif tag == "a" and "title" in attrs:
                self._book["title"] = attrs["title"]
                self._book["url"] = attrs.get("href", "")
            elif tag == "p" and "price_color" in classes:
                self._field = "price"
            elif tag == "p" and "availability" in classes:
                self._field = "availability"

        if tag == "li" and "next" in classes:
            self._in_next = True
        elif tag == "a" and self._in_next:
            self.next_href = attrs.get("href")

    def handle_endtag(self, tag):
        if tag == "p":
            self._field = None
        elif tag == "li":
            self._in_next = False
        elif tag == "article" and self._book is not None:
            self.books.append(self._book)
            self._book = None

    def handle_data(self, data):
        if self._book is None or self._field is None:
            return
        text = data.strip()
        if not text:
            return
        if self._field == "price":
            self._book["price"] = text.lstrip("Â").lstrip("£")
        elif self._field == "availability":
            self._book["in_stock"] = "in stock" in text.lower()


def parse_page(html: str, page_url: str):
    parser = BookPageParser()
    parser.feed(html)
    for book in parser.books:
        book["url"] = urljoin(page_url, book["url"])
    next_url = urljoin(page_url, parser.next_href) if parser.next_href else None
    return parser.books, next_url


def fetch(url: str) -> str:
    request = Request(url, headers={"User-Agent": "book-scraper-practice/1.0"})
    with urlopen(request, timeout=20) as response:
        return response.read().decode("utf-8")


def main():
    parser = argparse.ArgumentParser(description="Scrape books.toscrape.com into a CSV.")
    parser.add_argument("--pages", type=int, default=3, help="how many pages to scrape (default 3)")
    parser.add_argument("-o", "--output", default="books.csv")
    args = parser.parse_args()

    all_books, url, page = [], START_URL, 0
    while url and page < args.pages:
        page += 1
        print(f"Page {page}: {url}")
        books, url = parse_page(fetch(url), url)
        all_books.extend(books)
        time.sleep(1)  # be polite: don't hammer the server

    with open(args.output, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=["title", "price", "rating", "in_stock", "url"])
        writer.writeheader()
        writer.writerows(all_books)

    print(f"\nSaved {len(all_books)} books to {args.output}")
    if all_books:
        cheapest = min(all_books, key=lambda b: float(b["price"]))
        print(f"Cheapest: {cheapest['title']} (£{cheapest['price']})")


if __name__ == "__main__":
    main()
