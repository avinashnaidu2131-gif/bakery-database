# Bakery order database (SQLite)

The database behind a small bakery's order application: who ordered what, when it is due
and what has been paid.

## Run it
Needs Python 3.8+ with SQLite 3.37+. Nothing to install.

    python3 db.py rebuild    # build bakery.db from nothing, with sample data
    python3 db.py report     # show order balances
    python3 test.py          # run all the checks

## Files
| File | What it does |
|---|---|
| `001_schema.sql` | Six tables in third normal form, with keys and constraints |
| `002_notes_and_indexes.sql` | A later change: a notes column and indexes |
| `003_views_and_triggers.sql` | `order_summary`, `product_sales` and payment rules |
| `seed.sql` | Made-up sample data |
| `db.py` | Rebuild, migrate, backup, restore, report |
| `test.py`, `test_output.txt` | Checks and the output of one run |

## Migrations
Files run in number order. The database stores its version in `PRAGMA user_version`, so
`python3 db.py migrate` applies only new files. Each one runs in a transaction: if it fails,
nothing from it is kept. To change the schema, add `004_name.sql`; do not edit old files.

## Backup and restore
1. Back up (safe while the database is in use): `python3 db.py backup backup.db`
2. Stop the application.
3. Restore: `python3 db.py restore backup.db`
4. Confirm: `python3 db.py report`

Both commands run integrity and foreign key checks. A restore replaces all current data,
so anything saved after the backup is lost. Keep a copy of backups on another device.

`test.py` tests this: it backs up, deletes data, restores and compares the full contents. It also
restores after the database file is removed, and checks that a damaged backup is refused.

## Decisions
- **SQLite:** one bakery, one machine, no server to run. Many users writing at once would call for PostgreSQL.
- **Money in paise (integers):** avoids decimal rounding errors.
- **Price stored on each order item:** old orders stay correct when prices change.
- **Views:** totals and balances are calculated in one place instead of being stored.
- **Triggers:** SQLite has no stored procedures. Triggers stop over-payment, which a `CHECK` cannot do
  because it cannot read other tables.
- **Foreign keys:** SQLite enforces them only with `PRAGMA foreign_keys = ON`, so the application must set it.
