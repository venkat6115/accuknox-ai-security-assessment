import sqlite3
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from books import store
from users import load
from scores import analyze, get_scores


class Tasks(unittest.TestCase):
    def setUp(self):
        self.db = sqlite3.connect(":memory:")
        self.addCleanup(self.db.close)

    def test_upsert(self):
        for title in ["Original", "Writer's revised title"]:
            store(self.db, {"docs": [{"key": "1", "title": title}]})
        self.assertEqual(self.db.execute("SELECT * FROM books").fetchall(),
                         [("1", title, None, None)])

    def test_bad_documents(self):
        self.assertEqual(store(self.db, {"docs": [None, {}, {"title":"No key"}]}), 3)

    def test_bad_envelope(self):
        with self.assertRaises(ValueError):
            store(self.db, {"error": "unavailable"})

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
