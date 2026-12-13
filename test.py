"""Tests rebuild, migrations, rules, backup and restore. Uses a temporary folder."""
import contextlib
import io
import sqlite3
import tempfile
from pathlib import Path

import db as bakery


def snapshot(path):
    d = bakery.connect(path)
    result = (bakery.version(d), list(d.iterdump()))
    d.close()
    return result


def rejected(d, sql):
    try:
        d.execute(sql)
    except sqlite3.Error:
        return True
    return False


def passed(name):
    print("PASS", name)


with tempfile.TemporaryDirectory() as tmp, contextlib.ExitStack() as cleanup:
    tmp = Path(tmp)
    main, backup = tmp / "bakery.db", tmp / "backup.db"
    quiet = lambda: contextlib.redirect_stdout(io.StringIO())

    with quiet():
        bakery.rebuild(main)
    first = snapshot(main)
    with quiet():
        bakery.rebuild(main)
    assert snapshot(main) == first and first[0] == 3
    passed("rebuild from nothing gives the same database each time")

    old = bakery.connect(tmp / "old.db")
    with quiet():
        bakery.migrate(old, target=1)
    old.execute("INSERT INTO customers VALUES (1, 'Old Customer', '9000000009')")
    with quiet():
        bakery.migrate(old)
        bakery.migrate(old)
    assert bakery.version(old) == 3
    assert old.execute("SELECT COUNT(*) FROM customers").fetchone()[0] == 1
    passed("upgrading from version 1 keeps data, and re-running is safe")

    (tmp / "004_broken.sql").write_text("CREATE TABLE half_done (x); THIS IS NOT SQL;")
    try:
        bakery.migrate(old, folder=tmp)
        raise AssertionError("broken migration was accepted")
    except sqlite3.Error:
        pass
    assert bakery.version(old) == 3
    assert not old.execute("SELECT 1 FROM sqlite_master WHERE name = 'half_done'").fetchone()
    old.close()
    passed("a failing migration rolls back completely")

    d = bakery.connect(main)
    assert rejected(d, "INSERT INTO payments VALUES (9, 2, 999999, 'cash', '2026-12-13')")
    assert rejected(d, "UPDATE payments SET amount_paise = 999999 WHERE payment_id = 2")
    assert rejected(d, "DELETE FROM order_items WHERE order_id = 1 AND product_id = 1")
    assert rejected(d, "DELETE FROM customers WHERE customer_id = 1")
    assert snapshot(main) == first
    passed("over-payment and unsafe deletes are rejected")

    balance = d.execute("SELECT balance_paise FROM order_summary WHERE order_id = 2").fetchone()[0]
    assert balance == 30000
    passed("order_summary gives the right balance")

    bakery.copy(main, backup)
    d.execute("DELETE FROM payments")
    d.execute("DELETE FROM orders")
    d.close()
    assert snapshot(main) != first
    bakery.copy(backup, main)
    assert snapshot(main) == first
    passed("backup, delete data, restore: identical to the original")

    main.unlink()
    bakery.copy(backup, main)
    assert snapshot(main) == first
    passed("restore works when the database file is lost")

    junk = tmp / "junk.db"
    junk.write_text("this is not a database")
    for bad in (junk, tmp / "missing.db"):
        try:
            bakery.copy(bad, main)
            raise AssertionError("bad backup was accepted")
        except (sqlite3.Error, OSError, ValueError):
            pass
    assert snapshot(main) == first
    passed("a damaged or missing backup is refused and data is untouched")
