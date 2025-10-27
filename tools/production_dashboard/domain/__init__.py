"""Domain layer: events, models, repository interface"""

from .events import (
    DomainEvent,
    EventKind,
    EventFilter,
    QueryExecutedPayload,
    QueryFailedPayload,
    HealthCheckPayload,
    SystemStartupPayload,
    MetricsSnapshotPayload,
)
from .repository import (
    EventRepository,
    RepositoryError,
    RepositoryConnectionError,
    RepositoryWriteError,
    RepositoryReadError,
)

__all__ = [
    "DomainEvent",
    "EventKind",
    "EventFilter",
    "QueryExecutedPayload",
    "QueryFailedPayload",
    "HealthCheckPayload",
    "SystemStartupPayload",
    "MetricsSnapshotPayload",
    "EventRepository",
    "RepositoryError",
    "RepositoryConnectionError",
    "RepositoryWriteError",
    "RepositoryReadError",
]


