"""Download a web page and save it for the local search engine."""

import sqlite3
from pathlib import Path

import requests
from bs4 import BeautifulSoup

DATABASE_PATH = Path(__file__).resolve().parent / "database" / "search_engine.db"


def initialize_database():
    DATABASE_PATH.parent.mkdir(parents=True, exist_ok=True)
    with sqlite3.connect(DATABASE_PATH) as connection:
        connection.execute("""
            CREATE TABLE IF NOT EXISTS pages (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                url TEXT UNIQUE NOT NULL,
                title TEXT NOT NULL,
                content TEXT NOT NULL
            )
        """)


def crawl(url):
    response = requests.get(url, headers={"User-Agent": "PySearch/1.0"}, timeout=15)
    response.raise_for_status()
    soup = BeautifulSoup(response.text, "html.parser")
    title = soup.title.get_text(" ", strip=True) if soup.title else url
    for element in soup(["script", "style", "nav", "footer", "noscript"]):
        element.decompose()
    content = soup.get_text(" ", strip=True)

    initialize_database()
    with sqlite3.connect(DATABASE_PATH) as connection:
        connection.execute("""
            INSERT INTO pages (url, title, content) VALUES (?, ?, ?)
            ON CONFLICT(url) DO UPDATE SET
                title = excluded.title, content = excluded.content
        """, (url, title, content))
    print(f"Indexed: {title}\n{url}")


if __name__ == "__main__":
    website = input("Website to index [https://example.com]: ").strip()
    crawl(website or "https://example.com")
