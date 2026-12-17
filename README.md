# db-soft-delete-kit

Soft-delete, cascade-restore, tombstone retention, and purge helpers for relational (SQLite) schemas. A Python package for storage engines, SQLite internals, and caching that runs locally, with a test suite designed to pass completely offline.

## Problem

Hard deletes destroy audit history and break FK references. Soft deletes stamp `deleted_at`, hide rows from active queries, restore cascades, and purge only past retention.

## Quickstart

1. Install:

```bash
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
```

2. Demo soft delete:

```bash
db-soft-delete-kit --json
```

3. Python API:

```bash
python3 -c "import sqlite3; from db_soft_delete_kit import soft_delete; c=sqlite3.connect(':memory:'); c.execute('CREATE TABLE t (id INTEGER)'); print(soft_delete(c, 't', 1))"
```

## Architecture

The kit adds a nullable `deleted_at` column on demand, flips it to hide rows (active = deleted_at IS NULL), cascades by FK value, and hard-purges tombstones older than a cutoff ISO timestamp.

## Usage

```python
from db_soft_delete_kit import soft_delete, restore

soft_delete(conn, "authors", 1, cascade=[("books", "author_id")])
restore(conn, "authors", 1, cascade=[("books", "author_id")])
```

CLI flags: `--db PATH` and `--json`.

## License

Apache-2.0. See [LICENSE](LICENSE).
