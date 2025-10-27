"""
Repository Pattern: Abstract data access interface
===================================================

The repository provides a clean abstraction over storage.
Domain logic depends on this interface, NOT on SQLite, Postgres, or any concrete implementation.

Benefits:
- Testability: Mock the repository in unit tests
- Flexibility: Swap storage backends (SQLite → Postgres → DynamoDB)
- Centralized logic: All persistence concerns in one place
- Type safety: Explicit method signatures with type hints
"""

from abc import ABC, abstractmethod
from datetime import datetime
from typing import List, Optional, Dict, Any
from uuid import UUID

from .events import DomainEvent, EventFilter


class EventRepository(ABC):
    """
    Abstract event store interface.
    
    Implementations must guarantee:
    1. Atomicity: save_event is transactional
    2. Idempotency: Duplicate trace_ids are handled gracefully
    3. Durability: Events survive process crashes
    4. Ordering: Events are retrievable in chronological order
    """
    
    @abstractmethod
    def save_event(self, event: DomainEvent) -> bool:
        """
        Persist a single event atomically.
        
        Returns:
            True if event was saved, False if duplicate (idempotent)
        
        Raises:
            RepositoryError: On unrecoverable storage failure
        """
        pass
    
    @abstractmethod
    def save_events_batch(self, events: List[DomainEvent]) -> int:
        """
        Persist multiple events in a single transaction.
        
        Returns:
            Number of events successfully saved (skips duplicates)
        
        Raises:
            RepositoryError: On unrecoverable storage failure
        """
        pass
    
    @abstractmethod
    def query_events(self, filters: EventFilter) -> List[DomainEvent]:
        """
        Retrieve events matching filter criteria.
        
        Returns events ordered by timestamp (newest first by default).
        """
        pass
    
    @abstractmethod
    def get_event_by_id(self, trace_id: UUID) -> Optional[DomainEvent]:
        """Retrieve a specific event by its trace_id"""
        pass
    
    @abstractmethod
    def count_events(self, filters: Optional[EventFilter] = None) -> int:
        """Count events matching filter criteria"""
        pass
    
    @abstractmethod
    def get_latest_events(self, limit: int = 100) -> List[DomainEvent]:
        """Retrieve the N most recent events (convenience method)"""
        pass
    
    @abstractmethod
    def get_events_since(self, since: datetime, limit: int = 1000) -> List[DomainEvent]:
        """Retrieve all events after a given timestamp"""
        pass
    
    @abstractmethod
    def health_check(self) -> Dict[str, Any]:
        """
        Check repository health and return diagnostics.
        
        Returns dict with keys:
        - reachable: bool
        - last_write: datetime or None
        - last_read: datetime or None
        - event_count: int
        - storage_size_bytes: int
        """
        pass
    
    @abstractmethod
    def export_events(
        self,
        output_path: str,
        format: str = "json",
        filters: Optional[EventFilter] = None
    ) -> int:
        """
        Export events to file.
        
        Args:
            output_path: Destination file path
            format: 'json', 'parquet', or 'csv'
            filters: Optional filter to limit export
        
        Returns:
            Number of events exported
        """
        pass
    
    @abstractmethod
    def import_events(self, input_path: str, format: str = "json") -> int:
        """
        Import events from file (idempotent).
        
        Returns:
            Number of new events imported (skips duplicates)
        """
        pass
    
    @abstractmethod
    def create_backup(self, backup_path: str) -> bool:
        """
        Create a full backup of the event store.
        
        Returns:
            True if backup succeeded
        """
        pass
    
    @abstractmethod
    def close(self) -> None:
        """Release resources and close connections"""
        pass


class RepositoryError(Exception):
    """Base exception for repository operations"""
    pass


class RepositoryConnectionError(RepositoryError):
    """Failed to connect to storage backend"""
    pass


class RepositoryWriteError(RepositoryError):
    """Failed to write event to storage"""
    pass


class RepositoryReadError(RepositoryError):
    """Failed to read events from storage"""
    pass


