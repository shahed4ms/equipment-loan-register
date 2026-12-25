"""Track equipment checkouts and returns in a local SQLite database."""

import argparse
import sqlite3
from contextlib import closing


SCHEMA = """
CREATE TABLE IF NOT EXISTS loans (
    id INTEGER PRIMARY KEY,
    asset TEXT NOT NULL,
    borrower TEXT NOT NULL,
    checked_out_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    returned_at TEXT
);
CREATE UNIQUE INDEX IF NOT EXISTS one_active_loan
ON loans(asset) WHERE returned_at IS NULL;
"""


def checkout(db, asset, borrower):
    with db:
        cursor = db.execute(
            """INSERT INTO loans(asset, borrower) VALUES (?, ?)
               ON CONFLICT(asset) WHERE returned_at IS NULL DO NOTHING""",
            (asset, borrower),
        )
        return cursor.rowcount == 1


def checkin(db, asset):
    with db:
        cursor = db.execute(
            """UPDATE loans SET returned_at = CURRENT_TIMESTAMP
               WHERE asset = ? AND returned_at IS NULL""",
            (asset,),
        )
        return cursor.rowcount == 1


def nonempty(value):
    value = value.strip()
    if not value:
        raise argparse.ArgumentTypeError("value must contain text")
    return value


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--db", default="loans.db")
    commands = parser.add_subparsers(dest="command", required=True)
    add = commands.add_parser("checkout")
    add.add_argument("asset", type=nonempty)
    add.add_argument("borrower", type=nonempty)
    commands.add_parser("return").add_argument("asset", type=nonempty)
    active = commands.add_parser("list")
    active.add_argument("--show-checkout-date", action="store_true", help="include the UTC checkout timestamp")
    active.add_argument("--borrower", type=nonempty, help="filter by exact borrower name")
    history = commands.add_parser("history", help="show all loans for an asset")
    history.add_argument("asset", type=nonempty)
    args = parser.parse_args()

    try:
        with closing(sqlite3.connect(args.db)) as db:
            db.executescript(SCHEMA)
            if args.command == "checkout":
                if not checkout(db, args.asset, args.borrower):
                    parser.exit(1, f"{args.asset} is already checked out.\n")
                print(f"Checked out {args.asset} to {args.borrower}.")
            elif args.command == "return":
                if not checkin(db, args.asset):
                    parser.exit(1, f"{args.asset} has no active loan.\n")
                print(f"Returned {args.asset}.")
            elif args.command == "history":
                print("borrower\tchecked_out_at_utc\treturned_at_utc")
                for borrower, checked_out, returned in db.execute(
                    """SELECT borrower, checked_out_at, returned_at FROM loans
                       WHERE asset = ? ORDER BY id DESC""",
                    (args.asset,),
                ):
                    print(f"{borrower}\t{checked_out}\t{returned or 'active'}")
            else:
                query = "SELECT asset, borrower, checked_out_at FROM loans WHERE returned_at IS NULL"
                parameters = ()
                if args.borrower is not None:
                    query += " AND borrower = ?"
                    parameters = (args.borrower,)
                for asset, borrower, checked_out in db.execute(query + " ORDER BY asset", parameters):
                    fields = (asset, borrower, checked_out) if args.show_checkout_date else (asset, borrower)
                    print("\t".join(fields))
    except sqlite3.Error as error:
        parser.exit(1, f"Database error: {error}\n")


if __name__ == "__main__":
    main()
