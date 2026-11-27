"""Index pages stored by crawler.py and search them by matching words."""

import re
import sqlite3
from collections import defaultdict
from pathlib import Path

DATABASE_PATH = Path(__file__).resolve().parent / "database" / "search_engine.db"


def words(text):
    return re.findall(r"[a-z0-9]+", (text or "").lower())


def create_index():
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
        pages = connection.execute(
            "SELECT id, url, title, content FROM pages ORDER BY id"
        ).fetchall()

    index = defaultdict(set)
    documents = {}
    for page_id, url, title, content in pages:
        documents[page_id] = {
            "url": url,
            "title": title,
            "snippet": " ".join((content or "").split())[:240],
        }
        for word in set(words(f"{title} {content}")):
            index[word].add(page_id)
    return index, documents


def search(query, index, documents):
    scores = defaultdict(int)
    for word in set(words(query)):
        for page_id in index.get(word, set()):
            scores[page_id] += 1

    return sorted(
        ({**documents[page_id], "id": page_id, "score": score}
         for page_id, score in scores.items()),
        key=lambda result: (-result["score"], result["title"].lower()),
    )


if __name__ == "__main__":
    index, documents = create_index()
    query = input("Search: ")
    for result in search(query, index, documents):
        print(f"{result['title']} ({result['score']} matches): {result['url']}")
