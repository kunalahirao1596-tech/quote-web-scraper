# Quote Scraper

Collects quotes, authors and tags with `requests` and `BeautifulSoup`.

## How to run

    pip install -r requirements.txt
    python scraper.py

This creates `quotes.json` and `quotes.txt` and prints a summary.

## Source and why it is allowed

[quotes.toscrape.com](https://quotes.toscrape.com) is a website built for
practising web scraping. It was chosen for that reason.

## Politeness rules

- Only this practice site is scraped
- A descriptive User-Agent header is sent
- Each request has a 10 second timeout
- The script waits 1 second between pages
- No login pages or private data are accessed
- The script stops if a request fails
