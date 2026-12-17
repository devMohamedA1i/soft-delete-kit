"""CLI for db-soft-delete-kit."""

from __future__ import annotations

import argparse
import json
import sqlite3

from . import __version__
from .core import list_active, soft_delete, tombstone_stats


def build_parser():
    p = argparse.ArgumentParser(prog="db-soft-delete-kit", description="Soft-delete demo.")
    p.add_argument("--db", default=":memory:")
    p.add_argument("--json", action="store_true")
    p.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    return p


def main(argv=None):
    args = build_parser().parse_args(argv)
    conn = sqlite3.connect(args.db)
    conn.execute("CREATE TABLE IF NOT EXISTS docs (id INTEGER PRIMARY KEY, title TEXT)")
    conn.execute("INSERT OR IGNORE INTO docs VALUES (1, 'keep'), (2, 'drop')")
    conn.commit()
    deleted = soft_delete(conn, "docs", 2)
    result = {
        "deleted": deleted,
        "active": list_active(conn, "docs"),
        "stats": tombstone_stats(conn, "docs"),
    }
    conn.close()
    print(json.dumps(result, indent=2) if args.json else result)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
