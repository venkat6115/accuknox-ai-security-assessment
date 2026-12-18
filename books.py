import sqlite3
from contextlib import closing

import requests


def fetch(url, params=None):
    response = requests.get(url, params=params, timeout=10,
                            headers={"User-Agent": "BookLab/1.0 (https://github.com/venkat6115)"})
    response.raise_for_status()
    return response.json()


def fetch_books(query):
    params = {
        "q": query,
        "limit": 10,
        "fields": "key,title,author_name,first_publish_year",
    }
    data = fetch("https://openlibrary.org/search.json", params)
    if not isinstance(data, dict) or not isinstance(data.get("docs"), list):
        raise ValueError("Expected a list of books from Open Library.")
    return data["docs"]


def save_books(db, books):
    book_ids = []
    with db:
        db.execute("""
            CREATE TABLE IF NOT EXISTS books (
                work_id TEXT PRIMARY KEY,
                title TEXT NOT NULL,
                authors TEXT,
                first_year INTEGER
            )
        """)
        for book in books:
            if not isinstance(book, dict):
                continue
            work_id = book.get("key")
            title = book.get("title")
            if not isinstance(work_id, str) or not work_id.strip():
                continue
            if not isinstance(title, str) or not title.strip():
                continue

            names = book.get("author_name")
            if not isinstance(names, list):
                names = []
            authors = ", ".join(name.strip() for name in names if isinstance(name, str) and name.strip())
            year = book.get("first_publish_year")
            if type(year) is not int:
                year = None

            db.execute("""
                INSERT INTO books (work_id, title, authors, first_year)
                VALUES (?, ?, ?, ?)
                ON CONFLICT(work_id) DO UPDATE SET
                    title = excluded.title,
                    authors = excluded.authors,
                    first_year = excluded.first_year
            """, (work_id.strip(), title.strip(), authors or None, year))
            book_ids.append(work_id.strip())
    return book_ids


def display_books(db, book_ids):
    if not book_ids:
        print("No books found.")
        return

    # Use the work IDs from this search so earlier results stay out of the list.
    placeholders = ", ".join("?" for _ in book_ids)
    rows = db.execute(f"""
        SELECT title, authors, first_year FROM books
        WHERE work_id IN ({placeholders})
        ORDER BY title
    """, book_ids)
    print("Title | Author(s) | First published")
    for title, authors, year in rows:
        print(title, authors or "Unknown", year or "Unknown", sep=" | ")


def main():
    query = input("Enter a book name: ").strip()
    if not query:
        print("Please enter a book name.")
        return

    books = fetch_books(query)
    with closing(sqlite3.connect("books.db")) as db:
        book_ids = save_books(db, books)
        display_books(db, book_ids)


if __name__ == "__main__":
    try:
        main()
    except (requests.RequestException, ValueError, sqlite3.Error) as error:
        raise SystemExit(f"Book search failed: {error}") from error
