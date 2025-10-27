"""Infrastructure layer: concrete storage implementations"""

from .sqlite_repository import SQLiteEventRepository

__all__ = [
    "SQLiteEventRepository",
]


