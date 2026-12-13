"""Build, upgrade, back up and restore the bakery database.

    python3 db.py rebuild              delete bakery.db and build it from nothing
    python3 db.py migrate              apply new migrations, keeping data
    python3 db.py backup backup.db     copy bakery.db to backup.db
    python3 db.py restore backup.db    replace bakery.db with the backup
    python3 db.py report               show order balances
"""
import sqlite3
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
DB = HERE / "bakery.db"


def connect(path):
    db = sqlite3.connect(path, isolation_level=None)
    db.execute("PRAGMA foreign_keys = ON")
    return db


def version(db):
    return db.execute("PRAGMA user_version").fetchone()[0]


def migrate(db, folder=HERE, target=999):
    """Apply each NNN_name.sql newer than the database, all or nothing."""
    for file in sorted(Path(folder).glob("[0-9][0-9][0-9]_*.sql")):
        number = int(file.name[:3])
        if version(db) < number <= target:
            try:
                db.executescript(f"BEGIN;\n{file.read_text()}\nPRAGMA user_version = {number};\nCOMMIT;")
            except sqlite3.Error:
                if db.in_transaction:
                    db.execute("ROLLBACK")
                raise
            print("applied", file.name)


def rebuild(path):
    Path(path).unlink(missing_ok=True)
    db = connect(path)
    migrate(db)
    db.executescript(f"BEGIN;\n{(HERE / 'seed.sql').read_text()}\nCOMMIT;")
    db.close()


def check(db):
    """Stop if the database is damaged, has broken references or is empty."""
    if db.execute("PRAGMA integrity_check").fetchone()[0] != "ok":
        raise ValueError("integrity check failed")
    if db.execute("PRAGMA foreign_key_check").fetchall():
        raise ValueError("foreign key check failed")
    if version(db) == 0:
        raise ValueError("not a bakery database")


def copy(source, destination):
    """Check the source, then copy it with SQLite's online backup API."""
    if not Path(source).is_file():
        raise FileNotFoundError(source)
    if Path(source).resolve() == Path(destination).resolve():
        raise ValueError("source and destination are the same file")
    src = connect(source)
    try:
        check(src)
        dst = connect(destination)
        try:
            src.backup(dst)
            check(dst)
        finally:
            dst.close()
    finally:
        src.close()


def report(path):
    if not Path(path).is_file():
        sys.exit("No database yet. Run: python3 db.py rebuild")
    db = connect(path)
    print("order | customer     | status    | total   | paid    | due")
    for r in db.execute("SELECT order_id, full_name, status, total_paise, paid_paise, due_paise "
                        "FROM order_summary ORDER BY order_id"):
        print(f"{r[0]:5} | {r[1]:12} | {r[2]:9} | {r[3]/100:7.2f} | {r[4]/100:7.2f} | {r[5]/100:7.2f}")
    db.close()


def main(args):
    if args == ["rebuild"]:
        rebuild(DB)
    elif args == ["migrate"]:
        db = connect(DB)
        migrate(db)
        print("database is at version", version(db))
        db.close()
    elif len(args) == 2 and args[0] == "backup":
        copy(DB, args[1])
        print("backup written and checked:", args[1])
    elif len(args) == 2 and args[0] == "restore":
        copy(args[1], DB)
        print("restored and checked from:", args[1])
    elif args == ["report"]:
        report(DB)
    else:
        sys.exit(__doc__)


if __name__ == "__main__":
    main(sys.argv[1:])
