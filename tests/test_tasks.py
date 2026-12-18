import sqlite3
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from contextlib import redirect_stdout
from io import StringIO
from unittest.mock import patch

from books import display_books, fetch_books, save_books
from users import load
from scores import analyze, get_scores


class Tasks(unittest.TestCase):
    def setUp(self):
        self.db = sqlite3.connect(":memory:")
        self.addCleanup(self.db.close)

    def test_upsert(self):
        for title in ["Original", "Writer's revised title"]:
            save_books(self.db, [{"key": "1", "title": title}])
        self.assertEqual(self.db.execute("SELECT * FROM books").fetchall(),
                         [("1", title, None, None)])

    def test_bad_documents(self):
        self.assertEqual(save_books(self.db, [None, {}, {"title": "No key"}]), [])

    @patch("books.fetch", return_value={"error": "unavailable"})
    def test_bad_envelope(self, mock_fetch):
        with self.assertRaises(ValueError):
            fetch_books("Harry Potter")

    def test_current_search_only(self):
        save_books(self.db, [{"key": "1", "title": "Earlier book"}])
        ids = save_books(self.db, [{"key": "2", "title": "Current book"}])
        output = StringIO()
        with redirect_stdout(output):
            display_books(self.db, ids)
        self.assertIn("Current book", output.getvalue())
        self.assertNotIn("Earlier book", output.getvalue())
        self.assertEqual(self.db.execute("SELECT COUNT(*) FROM books").fetchone()[0], 2)

    def test_empty_search(self):
        save_books(self.db, [{"key": "1", "title": "Earlier book"}])
        output = StringIO()
        with redirect_stdout(output):
            display_books(self.db, [])
        self.assertEqual(output.getvalue().strip(), "No books found.")

    def test_http_scores(self):
        self.assertEqual(analyze(get_scores())[2], 82)

    def test_invalid_scores(self):
        for value in [-1, 101, True, "90", None, float("nan")]:
            with self.assertRaises(ValueError):
                analyze([{"name": "A", "score": value}])

    def test_empty_scores(self):
        with self.assertRaises(ValueError):
            analyze([])

    def test_import_twice(self):
        path = Path("data/users.csv")
        self.assertEqual(load(self.db, path), (2, 1, 1))
        self.assertEqual(load(self.db, path), (0, 3, 1))

    def test_bad_header(self):
        with TemporaryDirectory() as folder:
            path = Path(folder) / "bad.csv"
            path.write_text("name,age\nA,25\n")
            with self.assertRaises(ValueError):
                load(self.db, path)
