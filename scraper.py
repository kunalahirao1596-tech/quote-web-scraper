"""Scrape quotes from quotes.toscrape.com and save them as JSON and text."""

import json
import time
from collections import Counter
from urllib.parse import urljoin

import requests
from bs4 import BeautifulSoup

START_URL = "https://quotes.toscrape.com/"
HEADERS = {"User-Agent": "student-learning-scraper (practice project)"}
DELAY_SECONDS = 1

# All selectors are kept here, so they are easy to fix if the site changes
SELECTORS = {
    "quote": "div.quote",
    "text": "span.text",
    "author": "small.author",
    "tag": "a.tag",
    "next": "li.next a",
}


def fetch_page(url):
    """Download one page. Raises an error if the request fails."""
    response = requests.get(url, headers=HEADERS, timeout=10)
    print(f"Fetched {url} (status {response.status_code})")
    response.raise_for_status()
    return BeautifulSoup(response.content, "html.parser")


def parse_quotes(soup):
    """Return the quotes on one page as a list of dictionaries."""
    quotes = []
    for block in soup.select(SELECTORS["quote"]):
        text = block.select_one(SELECTORS["text"])
        author = block.select_one(SELECTORS["author"])
        if text is None or author is None:  # skip incomplete blocks
            continue
        quotes.append({
            "text": text.get_text(strip=True),
            "author": author.get_text(strip=True),
            "tags": [t.get_text(strip=True)
                     for t in block.select(SELECTORS["tag"])],
        })
    return quotes


def scrape():
    """Follow the Next link until there are no more pages."""
    url, quotes = START_URL, []
    while url:
        try:
            soup = fetch_page(url)
        except requests.RequestException as error:
            print(f"Request failed: {error}")
            print("Stopping early. Results may be incomplete.")
            break
        quotes.extend(parse_quotes(soup))
        next_link = soup.select_one(SELECTORS["next"])
        url = urljoin(url, next_link["href"]) if next_link else None
        if url:
            time.sleep(DELAY_SECONDS)  # be polite to the server
    return quotes


def save_json(quotes, path="quotes.json"):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(quotes, f, indent=2, ensure_ascii=False)


def save_text(quotes, path="quotes.txt"):
    with open(path, "w", encoding="utf-8") as f:
        for number, quote in enumerate(quotes, start=1):
            f.write(f"{number}. {quote['text']}\n")
            f.write(f"   Author: {quote['author']}\n")
            f.write(f"   Tags: {', '.join(quote['tags']) or 'none'}\n\n")


def print_summary(quotes):
    authors = Counter(q["author"] for q in quotes)
    tags = Counter(tag for q in quotes for tag in q["tags"])
    author, author_count = authors.most_common(1)[0]
    print(f"\nNumber of quotes  : {len(quotes)}")
    print(f"Most quoted author: {author} ({author_count})")
    if tags:
        tag, tag_count = tags.most_common(1)[0]
        print(f"Most common tag   : {tag} ({tag_count})")
    else:
        print("Most common tag   : none")


def main():
    quotes = scrape()
    if not quotes:
        print("No quotes found, so no files were written.")
        return
    save_json(quotes)
    save_text(quotes)
    print_summary(quotes)
    print("Saved quotes.json and quotes.txt")


if __name__ == "__main__":
    main()
