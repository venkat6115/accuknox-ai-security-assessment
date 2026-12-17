import csv
import re
import sqlite3
import sys
from contextlib import closing
from pathlib import Path


def load(db, path):
    inserted = duplicates = invalid = 0
    with path.open(encoding="utf-8-sig", newline="") as stream, db:
        reader = csv.DictReader(stream, strict=True)
        if sorted(reader.fieldnames or []) != ["email", "name"]:
            raise ValueError("Expected name and email columns only")
        db.execute("CREATE TABLE IF NOT EXISTS users(name TEXT NOT NULL, email TEXT PRIMARY KEY)")
        for row in reader:
            name = (row["name"] or "").strip()
            email = (row["email"] or "").strip().lower()
            if None in row or not name or not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", email):
                invalid += 1
                continue
            result = db.execute("INSERT INTO users VALUES (?,?) ON CONFLICT(email) DO NOTHING",
                                (name, email))
            inserted += result.rowcount
            duplicates += 1 - result.rowcount
    return inserted, duplicates, invalid


if __name__ == "__main__":
    try:
        with closing(sqlite3.connect("users.db")) as db:
            path = Path(sys.argv[1] if len(sys.argv) > 1 else "data/users.csv")
            print("Inserted: {} | Duplicates: {} | Invalid: {}".format(*load(db, path)))
    except (ValueError, OSError, csv.Error, sqlite3.Error) as error:
        raise SystemExit(f"Import failed: {error}") from error
