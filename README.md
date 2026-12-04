# Book Scraper

A Python web scraper that collects every book's **title, price, star rating, stock status and link** from [books.toscrape.com](https://books.toscrape.com), a website built for practising web scraping, and saves them to a CSV file.

## Features

- Follows the "next" button page by page
- Converts star ratings into numbers (1–5)
- Waits 1 second between pages so it doesn't overload the server
- Saves results to CSV, ready for Excel or Google Sheets
- No extra packages needed: uses only Python's built-in `urllib` and `html.parser`

## Usage

```
python scrape_books.py              # first 3 pages (60 books)
python scrape_books.py --pages 50   # the whole site (1,000 books)
python scrape_books.py -o my_books.csv
```

## Example output (books.csv)

| title | price | rating | in_stock |
|---|---|---|---|
| A Light in the Attic | 51.77 | 3 | True |
| Tipping the Velvet | 53.74 | 1 | True |
| Soumission | 50.10 | 1 | True |

## Scraping responsibly

Only scrape sites that allow it. Check their terms and `robots.txt`, keep request rates low, and don't collect personal data.
