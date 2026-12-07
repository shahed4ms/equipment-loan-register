import sqlite3
import tempfile
import unittest
from contextlib import closing
from pathlib import Path

from loan_register import SCHEMA, checkin, checkout


class LoanRegisterTest(unittest.TestCase):
    def test_duplicate_checkout_across_connections(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "loans.db"
            with closing(sqlite3.connect(path)) as first, closing(sqlite3.connect(path)) as second:
                first.executescript(SCHEMA)
                self.assertTrue(checkout(first, "CAM-01", "Alex"))
                self.assertFalse(checkout(second, "CAM-01", "Sam"))
                self.assertTrue(checkin(second, "CAM-01"))
                self.assertFalse(checkin(first, "CAM-01"))
                self.assertTrue(checkout(second, "CAM-01", "Sam"))
                self.assertEqual(
                    first.execute("SELECT borrower, returned_at IS NULL FROM loans ORDER BY id").fetchall(),
                    [("Alex", 0), ("Sam", 1)],
                )
