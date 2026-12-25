# Equipment Loan Register

A Python CLI for a lab or small office to track who has each shared item.
A SQLite partial unique index enforces one active loan per asset, even when
separate CLI processes use the same database. Returns preserve the loan
history. All user-supplied values are passed as SQL parameters.

## Setup and demo

Use Python 3.10+ with SQLite 3.24+. No external packages are required.
The asset and borrower below are fictional. Run the demo with a fresh database.

```sh
python3 loan_register.py --db demo.db checkout CAM-01 Alex
python3 loan_register.py --db demo.db list
python3 loan_register.py --db demo.db return CAM-01
python3 -m unittest -v
```

```text
Checked out CAM-01 to Alex.
CAM-01	Alex
Returned CAM-01.
```

A duplicate checkout exits with status 1 and leaves the active loan intact.
Asset IDs are case-sensitive. This is a local single-file register with no
asset catalogue, user authentication, or due-date tracking.

**Resume bullet** — Built a Python and SQLite equipment register that prevents
duplicate active loans with a partial unique index, verified across two
database connections.

## View an asset's loan history

```sh
python3 loan_register.py --db loans.db history "Camera-01"
```

The report shows borrowers and UTC timestamps, newest checkout first. Active loans show `active` in the return column. An asset with no loans produces only the header.

## Find active loans by borrower

```sh
python3 loan_register.py --db loans.db list --borrower "Sam Rivera"
```

The filter matches the exact borrower name. Results include active loans only and stay sorted by asset.

## Show checkout dates for active loans

```sh
python3 loan_register.py --db loans.db list --show-checkout-date
```

The third tab-separated column contains the checkout timestamp in UTC. This works with `--borrower` and uses timestamps already recorded in existing databases.
