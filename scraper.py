import json
import time
from collections import Counter
from pathlib import Path
from urllib.parse import urljoin

import requests
from bs4 import BeautifulSoup

BASE_URL = "https://quotes.toscrape.com"
HEADERS = {
    "User-Agent": "InternCircle-Learning-Project/1.0 (polite educational scraper)"
}
OUTPUT_JSON = Path("quotes.json")
OUTPUT_TEXT = Path("quotes.txt")
REQUEST_DELAY = 1


def scrape_quotes():
    """Collect quotes, authors, and tags from all pages of the practice website."""
    url = BASE_URL + "/"
    all_quotes = []

    with requests.Session() as session:
        session.headers.update(HEADERS)

        while url:
            try:
                response = session.get(url, timeout=10)
                response.raise_for_status()
            except requests.RequestException as error:
                print(f"Request failed while fetching {url}: {error}")
                break

            soup = BeautifulSoup(response.text, "html.parser")

            for quote_box in soup.select("div.quote"):
                text_element = quote_box.select_one("span.text")
                author_element = quote_box.select_one("small.author")

                # Skip incomplete quote cards safely.
                if text_element is None or author_element is None:
                    continue

                tags = [
                    tag.get_text(strip=True)
                    for tag in quote_box.select("a.tag")
                ]

                all_quotes.append({
                    "text": text_element.get_text(strip=True),
                    "author": author_element.get_text(strip=True),
                    "tags": tags
                })

            next_link = soup.select_one("li.next a")
            url = urljoin(BASE_URL, next_link["href"]) if next_link else None

            if url:
                time.sleep(REQUEST_DELAY)

    return all_quotes


def save_json(quotes):
    """Save scraped records as formatted JSON."""
    with OUTPUT_JSON.open("w", encoding="utf-8") as file:
        json.dump(quotes, file, indent=2, ensure_ascii=False)


def save_text(quotes):
    """Save the same records in a human-readable text file."""
    with OUTPUT_TEXT.open("w", encoding="utf-8") as file:
        for number, quote in enumerate(quotes, start=1):
            file.write(f"{number}. {quote['text']}\n")
            file.write(f"   Author: {quote['author']}\n")
            file.write(f"   Tags: {', '.join(quote['tags']) or 'None'}\n\n")


def print_summary(quotes):
    """Print the total count, most quoted author, and most common tag."""
    print("\n----- SCRAPING SUMMARY -----")
    print(f"Total quotes collected: {len(quotes)}")

    if not quotes:
        print("No quotes were collected. Check your internet connection and try again.")
        return

    author_counts = Counter(quote["author"] for quote in quotes)
    tag_counts = Counter(
        tag for quote in quotes for tag in quote["tags"]
    )

    most_common_author, author_count = author_counts.most_common(1)[0]
    print(f"Most quoted author: {most_common_author} ({author_count} quotes)")

    if tag_counts:
        most_common_tag, tag_count = tag_counts.most_common(1)[0]
        print(f"Most common tag: {most_common_tag} ({tag_count} times)")
    else:
        print("Most common tag: No tags found")


def main():
    print("Starting the quotes scraper...")
    quotes = scrape_quotes()

    save_json(quotes)
    save_text(quotes)

    print(f"\nSaved {len(quotes)} quotes to {OUTPUT_JSON} and {OUTPUT_TEXT}.")
    print_summary(quotes)


if __name__ == "__main__":
    main()
