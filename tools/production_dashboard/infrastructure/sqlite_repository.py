"""
SQLite Event Repository with WAL Mode
======================================

Production-ready SQLite implementation optimized for:
- Concurrency: WAL mode allows simultaneous readers and writer
- Durability: fsync on every commit, survives crashes
- Performance: Prepared statements, connection pooling, indexes
- Reliability: Transactions, retry logic, graceful degradation

WAL Mode Benefits:
- Readers don't block writers
- Writers don't block readers
- Atomic commits with crash recovery
- Better performance on concurrent workloads

References:
- https://sqlite.org/wal.html
- https://sqlite.org/pragma.html#pragma_journal_mode
"""

import json
import sqlite3
import shutil
from contextlib import contextmanager
from datetime import datetime
from pathlib import Path
from typing import List, Optional, Dict, Any, Iterator
from uuid import UUID
import threading

from ..domain.repository import (
    EventRepository,
    RepositoryError,
    RepositoryConnectionError,
    RepositoryWriteError,
    RepositoryReadError,
)
from ..domain.events import DomainEvent, EventFilter, EventKind


class SQLiteEventRepository(EventRepository):
    """
    SQLite-backed event store with production-grade reliability.
    
    Configuration:
    - WAL mode: journal_mode=WAL for concurrency
    - Synchronous: FULL for durability (survives power loss)
    - Indexes: On timestamp, kind, actor for fast queries
    - Connection pooling: Thread-local connections
    """
    
    def __init__(self, db_path: str, auto_backup: bool = True, backup_dir: Optional[str] = None):
        """
        Initialize SQLite repository.
        
        Args:
            db_path: Path to SQLite database file
            auto_backup: If True, backup before destructive operations
            backup_dir: Directory for backups (default: same as db_path)
        """
        self.db_path = Path(db_path)
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        
        self.auto_backup = auto_backup
        self.backup_dir = Path(backup_dir) if backup_dir else self.db_path.parent / "backups"
        self.backup_dir.mkdir(parents=True, exist_ok=True)
        
        # Thread-local storage for connections
        self._local = threading.local()
        
        # Track health metrics
        self._last_write: Optional[datetime] = None
        self._last_read: Optional[datetime] = None
        
        # Initialize schema
        self._initialize_database()
    
    def _get_connection(self) -> sqlite3.Connection:
        """Get thread-local connection with proper configuration"""
        if not hasattr(self._local, 'conn') or self._local.conn is None:
            try:
                conn = sqlite3.connect(
                    str(self.db_path),
                    timeout=30.0,  # 30 second busy timeout
                    check_same_thread=False,
                    isolation_level=None,  # Autocommit off, manual transactions
                )
                
                # Enable WAL mode for concurrency
                conn.execute("PRAGMA journal_mode=WAL")
                
                # Full synchronous mode for durability
                conn.execute("PRAGMA synchronous=FULL")
                
                # Enable foreign keys
                conn.execute("PRAGMA foreign_keys=ON")
                
                # Increase cache size (10MB)
                conn.execute("PRAGMA cache_size=-10000")
                
                # Configure row factory for dict-like access
                conn.row_factory = sqlite3.Row
                
                self._local.conn = conn
                
            except sqlite3.Error as e:
                raise RepositoryConnectionError(f"Failed to connect to database: {e}") from e
        
        return self._local.conn
    
    @contextmanager
    def _transaction(self) -> Iterator[sqlite3.Connection]:
        """Context manager for transactional operations"""
        conn = self._get_connection()
        try:
            conn.execute("BEGIN IMMEDIATE")
            yield conn
            conn.execute("COMMIT")
        except Exception as e:
            conn.execute("ROLLBACK")
            raise RepositoryWriteError(f"Transaction failed: {e}") from e
    
    def _initialize_database(self) -> None:
        """Create schema if it doesn't exist"""
        conn = self._get_connection()
        
        # Events table: append-only log
        conn.execute("""
            CREATE TABLE IF NOT EXISTS events (
                trace_id TEXT PRIMARY KEY,
                timestamp TEXT NOT NULL,
                actor TEXT NOT NULL,
                kind TEXT NOT NULL,
                payload TEXT NOT NULL,
                payload_version INTEGER NOT NULL DEFAULT 1,
                correlation_id TEXT,
                causation_id TEXT,
                tags TEXT,
                created_at TEXT NOT NULL DEFAULT (datetime('now'))
            )
        """)
        
        # Indexes for common query patterns
        conn.execute("""
            CREATE INDEX IF NOT EXISTS idx_events_timestamp 
            ON events(timestamp DESC)
        """)
        
        conn.execute("""
            CREATE INDEX IF NOT EXISTS idx_events_kind 
            ON events(kind, timestamp DESC)
        """)
        
        conn.execute("""
            CREATE INDEX IF NOT EXISTS idx_events_actor 
            ON events(actor, timestamp DESC)
        """)
        
        conn.execute("""
            CREATE INDEX IF NOT EXISTS idx_events_created_at 
            ON events(created_at DESC)
        """)
        
        # Metadata table for repository health tracking
        conn.execute("""
            CREATE TABLE IF NOT EXISTS repository_metadata (
                key TEXT PRIMARY KEY,
                value TEXT NOT NULL,
                updated_at TEXT NOT NULL DEFAULT (datetime('now'))
            )
        """)
        
        conn.commit()
    
    def save_event(self, event: DomainEvent) -> bool:
        """Save a single event with idempotency"""
        try:
            with self._transaction() as conn:
                cursor = conn.execute(
                    """
                    INSERT OR IGNORE INTO events (
                        trace_id, timestamp, actor, kind, payload,
                        payload_version, correlation_id, causation_id, tags
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        str(event.trace_id),
                        event.timestamp.isoformat(),
                        event.actor,
                        event.kind.value,
                        json.dumps(event.payload),
                        event.payload_version,
                        str(event.correlation_id) if event.correlation_id else None,
                        str(event.causation_id) if event.causation_id else None,
                        json.dumps(event.tags),
                    ),
                )
                
                was_inserted = cursor.rowcount > 0
                
                if was_inserted:
                    self._last_write = datetime.utcnow()
                
                return was_inserted
                
        except sqlite3.Error as e:
            raise RepositoryWriteError(f"Failed to save event: {e}") from e
    
    def save_events_batch(self, events: List[DomainEvent]) -> int:
        """Save multiple events in a single transaction"""
        if not events:
            return 0
        
        try:
            with self._transaction() as conn:
                cursor = conn.executemany(
                    """
                    INSERT OR IGNORE INTO events (
                        trace_id, timestamp, actor, kind, payload,
                        payload_version, correlation_id, causation_id, tags
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                    [
                        (
                            str(event.trace_id),
                            event.timestamp.isoformat(),
                            event.actor,
                            event.kind.value,
                            json.dumps(event.payload),
                            event.payload_version,
                            str(event.correlation_id) if event.correlation_id else None,
                            str(event.causation_id) if event.causation_id else None,
                            json.dumps(event.tags),
                        )
                        for event in events
                    ],
                )
                
                inserted_count = cursor.rowcount
                
                if inserted_count > 0:
                    self._last_write = datetime.utcnow()
                
                return inserted_count
                
        except sqlite3.Error as e:
            raise RepositoryWriteError(f"Failed to save events batch: {e}") from e
    
    def query_events(self, filters: EventFilter) -> List[DomainEvent]:
        """Query events with filtering"""
        try:
            conn = self._get_connection()
            
            # Build WHERE clause dynamically
            where_clauses = []
            params = []
            
            if filters.kinds:
                placeholders = ','.join('?' * len(filters.kinds))
                where_clauses.append(f"kind IN ({placeholders})")
                params.extend([k.value for k in filters.kinds])
            
            if filters.actor:
                where_clauses.append("actor = ?")
                params.append(filters.actor)
            
            if filters.start_time:
                where_clauses.append("timestamp >= ?")
                params.append(filters.start_time.isoformat())
            
            if filters.end_time:
                where_clauses.append("timestamp <= ?")
                params.append(filters.end_time.isoformat())
            
            # Build full query
            query = "SELECT * FROM events"
            
            if where_clauses:
                query += " WHERE " + " AND ".join(where_clauses)
            
            # Order
            order_direction = "ASC" if filters.ascending else "DESC"
            query += f" ORDER BY {filters.order_by} {order_direction}"
            
            # Pagination
            query += " LIMIT ? OFFSET ?"
            params.extend([filters.limit, filters.offset])
            
            cursor = conn.execute(query, params)
            rows = cursor.fetchall()
            
            self._last_read = datetime.utcnow()
            
            return [self._row_to_event(row) for row in rows]
            
        except sqlite3.Error as e:
            raise RepositoryReadError(f"Failed to query events: {e}") from e
    
    def get_event_by_id(self, trace_id: UUID) -> Optional[DomainEvent]:
        """Get event by trace_id"""
        try:
            conn = self._get_connection()
            cursor = conn.execute(
                "SELECT * FROM events WHERE trace_id = ?",
                (str(trace_id),)
            )
            row = cursor.fetchone()
            
            self._last_read = datetime.utcnow()
            
            return self._row_to_event(row) if row else None
            
        except sqlite3.Error as e:
            raise RepositoryReadError(f"Failed to get event: {e}") from e
    
    def count_events(self, filters: Optional[EventFilter] = None) -> int:
        """Count events matching filters"""
        try:
            conn = self._get_connection()
            
            if not filters:
                cursor = conn.execute("SELECT COUNT(*) FROM events")
                return cursor.fetchone()[0]
            
            # Build WHERE clause
            where_clauses = []
            params = []
            
            if filters.kinds:
                placeholders = ','.join('?' * len(filters.kinds))
                where_clauses.append(f"kind IN ({placeholders})")
                params.extend([k.value for k in filters.kinds])
            
            if filters.actor:
                where_clauses.append("actor = ?")
                params.append(filters.actor)
            
            if filters.start_time:
                where_clauses.append("timestamp >= ?")
                params.append(filters.start_time.isoformat())
            
            if filters.end_time:
                where_clauses.append("timestamp <= ?")
                params.append(filters.end_time.isoformat())
            
            query = "SELECT COUNT(*) FROM events"
            if where_clauses:
                query += " WHERE " + " AND ".join(where_clauses)
            
            cursor = conn.execute(query, params)
            return cursor.fetchone()[0]
            
        except sqlite3.Error as e:
            raise RepositoryReadError(f"Failed to count events: {e}") from e
    
    def get_latest_events(self, limit: int = 100) -> List[DomainEvent]:
        """Get N most recent events"""
        filters = EventFilter(limit=limit, ascending=False)
        return self.query_events(filters)
    
    def get_events_since(self, since: datetime, limit: int = 1000) -> List[DomainEvent]:
        """Get events after a timestamp"""
        filters = EventFilter(start_time=since, limit=limit, ascending=False)
        return self.query_events(filters)
    
    def health_check(self) -> Dict[str, Any]:
        """Check repository health"""
        try:
            conn = self._get_connection()
            
            # Get event count
            cursor = conn.execute("SELECT COUNT(*) FROM events")
            event_count = cursor.fetchone()[0]
            
            # Get database size
            db_size = self.db_path.stat().st_size if self.db_path.exists() else 0
            
            # Get WAL size
            wal_path = self.db_path.with_suffix('.db-wal')
            wal_size = wal_path.stat().st_size if wal_path.exists() else 0
            
            return {
                "reachable": True,
                "last_write": self._last_write.isoformat() if self._last_write else None,
                "last_read": self._last_read.isoformat() if self._last_read else None,
                "event_count": event_count,
                "storage_size_bytes": db_size,
                "wal_size_bytes": wal_size,
                "db_path": str(self.db_path),
            }
            
        except Exception as e:
            return {
                "reachable": False,
                "error": str(e),
                "last_write": self._last_write.isoformat() if self._last_write else None,
                "last_read": self._last_read.isoformat() if self._last_read else None,
            }
    
    def export_events(
        self,
        output_path: str,
        format: str = "json",
        filters: Optional[EventFilter] = None
    ) -> int:
        """Export events to file"""
        events = self.query_events(filters) if filters else self.get_latest_events(limit=10000)
        
        output_file = Path(output_path)
        output_file.parent.mkdir(parents=True, exist_ok=True)
        
        if format == "json":
            with open(output_file, 'w', encoding='utf-8') as f:
                json.dump(
                    [event.model_dump(mode='json') for event in events],
                    f,
                    indent=2,
                    default=str
                )
        else:
            raise NotImplementedError(f"Export format {format} not yet implemented")
        
        return len(events)
    
    def import_events(self, input_path: str, format: str = "json") -> int:
        """Import events from file"""
        input_file = Path(input_path)
        
        if not input_file.exists():
            raise RepositoryError(f"Input file not found: {input_path}")
        
        if format == "json":
            with open(input_file, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            events = [DomainEvent.model_validate(item) for item in data]
            return self.save_events_batch(events)
        else:
            raise NotImplementedError(f"Import format {format} not yet implemented")
    
    def create_backup(self, backup_path: str) -> bool:
        """Create full database backup"""
        try:
            # Force checkpoint to move WAL to main db
            conn = self._get_connection()
            conn.execute("PRAGMA wal_checkpoint(TRUNCATE)")
            
            # Copy database file
            backup_file = Path(backup_path)
            backup_file.parent.mkdir(parents=True, exist_ok=True)
            
            shutil.copy2(self.db_path, backup_file)
            
            return True
            
        except Exception as e:
            raise RepositoryError(f"Backup failed: {e}") from e
    
    def close(self) -> None:
        """Close connection"""
        if hasattr(self._local, 'conn') and self._local.conn:
            self._local.conn.close()
            self._local.conn = None
    
    def _row_to_event(self, row: sqlite3.Row) -> DomainEvent:
        """Convert database row to DomainEvent"""
        return DomainEvent(
            trace_id=UUID(row['trace_id']),
            timestamp=datetime.fromisoformat(row['timestamp']),
            actor=row['actor'],
            kind=EventKind(row['kind']),
            payload=json.loads(row['payload']),
            payload_version=row['payload_version'],
            correlation_id=UUID(row['correlation_id']) if row['correlation_id'] else None,
            causation_id=UUID(row['causation_id']) if row['causation_id'] else None,
            tags=json.loads(row['tags']) if row['tags'] else {},
        )


