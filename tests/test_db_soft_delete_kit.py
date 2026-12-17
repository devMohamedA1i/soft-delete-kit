import json
import sqlite3

from db_soft_delete_kit import list_active, purge_expired, restore, soft_delete, tombstone_stats
from db_soft_delete_kit.cli import main


def make_conn():
    conn = sqlite3.connect(":memory:")
    conn.execute("CREATE TABLE authors (id INTEGER PRIMARY KEY, name TEXT)")
    conn.execute("CREATE TABLE books (id INTEGER PRIMARY KEY, author_id INTEGER, title TEXT)")
    conn.execute("INSERT INTO authors VALUES (1, 'Ada')")
    conn.execute("INSERT INTO books VALUES (10, 1, 'T1'), (11, 1, 'T2')")
    conn.commit()
    return conn


def test_soft_delete_cascade_and_restore():
    conn = make_conn()
    result = soft_delete(conn, "authors", 1, cascade=[("books", "author_id")])
    assert result["deleted"] is True
    assert result["cascaded"] == {"books": 2}
    assert list_active(conn, "authors") == []
    assert tombstone_stats(conn, "books")["active"] == 0
    restored = restore(conn, "authors", 1, cascade=[("books", "author_id")])
    assert restored["restored"] is True
    assert len(list_active(conn, "books")) == 2


def test_purge_expired():
    conn = make_conn()
    soft_delete(conn, "authors", 1)
    purged = purge_expired(conn, "authors", "2999-01-01T00:00:00+00:00")
    assert purged["purged"] == 1
    assert tombstone_stats(conn, "authors")["total"] == 0


def test_cli(capsys):
    assert main(["--json"]) == 0
    payload = json.loads(capsys.readouterr().out)
    assert payload["stats"]["deleted"] == 1
