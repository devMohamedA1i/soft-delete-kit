"""Soft-delete and tombstone helpers."""

from .core import (
    ensure_soft_delete_columns,
    list_active,
    purge_expired,
    restore,
    soft_delete,
    tombstone_stats,
)

__version__ = "0.1.0"
__all__ = [
    "ensure_soft_delete_columns",
    "list_active",
    "purge_expired",
    "restore",
    "soft_delete",
    "tombstone_stats",
]
