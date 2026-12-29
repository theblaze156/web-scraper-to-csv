# Web Scraper to CSV/JSON

Scrapes every book from the public scraping-practice site [books.toscrape.com](https://books.toscrape.com) and saves the result to `data.csv` and `data.json`.

## What it collects

For each book: `title`, `price_gbp`, `rating` (1–5), `availability`, `url`.

It follows the "next" link on every catalogue page (pagination), retries failed requests up to 3 times, and stops with an error if the page markup is not what it expects instead of silently writing empty rows.

## Setup

Requires Python 3.10+.

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Run

```bash
python scraper.py
```

Options:

```bash
python scraper.py --max-pages 2          # only the first 2 pages
python scraper.py --csv out.csv --json out.json
python scraper.py --delay 0.5            # pause between pages
```

## Output

A full run on 2026-12-29 scraped 50 pages and wrote 1000 books (1000 unique URLs) to both files. The committed `data.csv` and `data.json` are that real output.

`data.csv` (first rows):

```
title,price_gbp,rating,availability,url
A Light in the Attic,51.77,3,In stock,https://books.toscrape.com/catalogue/a-light-in-the-attic_1000/index.html
Tipping the Velvet,53.74,1,In stock,https://books.toscrape.com/catalogue/tipping-the-velvet_999/index.html
```

`data.json`: a list of objects with the same fields.
