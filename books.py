"""Fetch Open Library works and read their metadata back from SQLite."""
import argparse
import json
import sqlite3
from contextlib import closing
from pathlib import Path
from urllib.parse import urlencode
from urllib.request import Request, urlopen


def fetch(url):
    request = Request(url, headers={"User-Agent": "BookLab/1.0 (https://github.com/venkat6115)"})
    with urlopen(request, timeout=12) as response:
        return json.load(response)


def normalize(doc):
    if not isinstance(doc, dict):
        return None
    key, title = doc.get("key"), doc.get("title")
    if not all(isinstance(s, str) and s.strip() for s in (key, title)):
        return None
    authors = doc.get("author_name")
    names = [s.strip() for s in authors if isinstance(s, str) and s.strip()] if isinstance(authors, list) else []
    year = doc.get("first_publish_year")
    return key.strip(), title.strip(), ", ".join(names) or None, year if type(year) is int else None


def store(db, payload):
    if not isinstance(payload, dict) or not isinstance(payload.get("docs"), list):
        raise ValueError("Expected an Open Library docs list")
    rows = [row for doc in payload["docs"] if (row := normalize(doc))]
    with db:
        db.execute("""CREATE TABLE IF NOT EXISTS books (
            work_id TEXT PRIMARY KEY, title TEXT NOT NULL, authors TEXT, first_year INTEGER)""")
        db.executemany("""INSERT INTO books VALUES (?,?,?,?)
            ON CONFLICT(work_id) DO UPDATE SET title=excluded.title,
            authors=excluded.authors, first_year=excluded.first_year""", rows)
    return len(payload["docs"]) - len(rows)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--offline", action="store_true")
    parser.add_argument("--query", default="tolkien")
    args = parser.parse_args()
    params = urlencode(dict(q=args.query, limit=10, fields="key,title,author_name,first_publish_year"))
    if args.offline:
        payload = json.loads(Path("data/books.json").read_text(encoding="utf8"))
    else:
        payload = fetch("https://openlibrary.org/search.json?" + params)
    with closing(sqlite3.connect("sample.db" if args.offline else "books.db")) as db:
        print("Skipped invalid records:", store(db, payload))
        print("All saved works | Author(s) | First published")
        for title, authors, year in db.execute("SELECT title,authors,first_year FROM books ORDER BY title"):
            print(title, authors or "Unknown", year if year is not None else "Unknown", sep=" | ")


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, sqlite3.Error) as error:
        raise SystemExit(f"Book retrieval failed: {error}") from error
