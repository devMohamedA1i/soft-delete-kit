"""Soft-delete, tombstone retention, and cascade-restore helpers for SQLite schemas."""

from __future__ import annotations

from datetime import UTC, datetime


def _quote(name):
    return '"' + str(name).replace('"', '""') + '"'


def _now_iso():
    return datetime.now(UTC).isoformat()


def ensure_soft_delete_columns(conn, table, deleted_at="deleted_at"):
    cols = [r[1] for r in conn.execute(f"PRAGMA table_info({_quote(table)})")]
    if not cols:
        raise ValueError(f"unknown table: {table}")
    if deleted_at not in cols:
        conn.execute(f"ALTER TABLE {_quote(table)} ADD COLUMN {_quote(deleted_at)} TEXT")
        conn.commit()
    return {"table": table, "column": deleted_at, "added": deleted_at not in cols}


def soft_delete(conn, table, row_id, id_column="id", deleted_at="deleted_at", cascade=None):
    """Mark row deleted; cascade: [(child_table, fk_column)] also marks children."""
    ensure_soft_delete_columns(conn, table, deleted_at)
    cursor = conn.execute(
        f"UPDATE {_quote(table)} SET {_quote(deleted_at)} = ? "
        f"WHERE {_quote(id_column)} = ? AND {_quote(deleted_at)} IS NULL",
        (_now_iso(), row_id),
    )
    affected = cursor.rowcount or 0
    cascaded = {}
    if cascade and affected:
        for child_table, fk_column in cascade:
            ensure_soft_delete_columns(conn, child_table, deleted_at)
            cur = conn.execute(
                f"UPDATE {_quote(child_table)} SET {_quote(deleted_at)} = ? "
                f"WHERE {_quote(fk_column)} = ? AND {_quote(deleted_at)} IS NULL",
                (_now_iso(), row_id),
            )
            cascaded[child_table] = cur.rowcount or 0
    conn.commit()
    return {"table": table, "id": row_id, "deleted": affected > 0, "cascaded": cascaded}


def restore(conn, table, row_id, id_column="id", deleted_at="deleted_at", cascade=None):
    cursor = conn.execute(
        f"UPDATE {_quote(table)} SET {_quote(deleted_at)} = NULL WHERE {_quote(id_column)} = ?",
        (row_id,),
    )
    restored = cursor.rowcount or 0
    cascaded = {}
    if cascade and restored:
        for child_table, fk_column in cascade:
            cur = conn.execute(
                f"UPDATE {_quote(child_table)} SET {_quote(deleted_at)} = NULL "
                f"WHERE {_quote(fk_column)} = ?",
                (row_id,),
            )
            cascaded[child_table] = cur.rowcount or 0
    conn.commit()
    return {"table": table, "id": row_id, "restored": restored > 0, "cascaded": cascaded}


def list_active(conn, table, deleted_at="deleted_at", limit=100):
    rows = conn.execute(
        f"SELECT * FROM {_quote(table)} WHERE {_quote(deleted_at)} IS NULL LIMIT ?", (int(limit),)
    ).fetchall()
    cols = [d[0] for d in conn.execute(f"SELECT * FROM {_quote(table)} LIMIT 0").description or []]
    return [dict(zip(cols, row, strict=True)) for row in rows]


def purge_expired(conn, table, older_than_iso, deleted_at="deleted_at"):
    cursor = conn.execute(
        f"DELETE FROM {_quote(table)} WHERE {_quote(deleted_at)} IS NOT NULL "
        f"AND {_quote(deleted_at)} < ?",
        (older_than_iso,),
    )
    conn.commit()
    return {"purged": cursor.rowcount or 0}


def tombstone_stats(conn, table, deleted_at="deleted_at"):
    total = conn.execute(f"SELECT COUNT(*) FROM {_quote(table)}").fetchone()[0]
    deleted = conn.execute(
        f"SELECT COUNT(*) FROM {_quote(table)} WHERE {_quote(deleted_at)} IS NOT NULL"
    ).fetchone()[0]
    return {"total": total, "deleted": deleted, "active": total - deleted}
