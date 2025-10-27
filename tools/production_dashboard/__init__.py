"""
Production-Ready Event-Sourced Dashboard
=========================================

A stateless, restart-safe Streamlit dashboard backed by durable event storage.

Architecture:
- Domain: Events, models, repository interface
- Infrastructure: SQLite WAL, DuckDB/Parquet analytics  
- Services: Business logic, rehydration, metrics
- UI: Stateless Streamlit views

Key Features:
- Event sourcing: All state mutations as immutable events
- Stateless UI: Process can restart without data loss
- Durable storage: SQLite WAL for ACID guarantees
- Analytics-friendly: DuckDB/Parquet for fast aggregations
- Production-grade: Health checks, backups, exports, observability

Usage:
    from tools.production_dashboard import create_dashboard_service
    
    service = create_dashboard_service()
    state = service.rehydrate()  # Rebuild from events
    service.log_query_execution(...)
"""

__version__ = "1.0.0"

from .config import ApplicationConfig, get_config, reset_config
from .domain.events import (
    DomainEvent,
    EventKind,
    EventFilter,
    QueryExecutedPayload,
    QueryFailedPayload,
    HealthCheckPayload,
)
from .domain.repository import EventRepository, RepositoryError
from .infrastructure.sqlite_repository import SQLiteEventRepository
from .services.dashboard_service import DashboardService, DashboardState


def create_dashboard_service(config: ApplicationConfig = None) -> DashboardService:
    """
    Factory to create dashboard service with all dependencies.
    
    This is the main entry point for application code.
    """
    if config is None:
        config = get_config()
    
    # Create repository
    repository = SQLiteEventRepository(
        db_path=str(config.database.db_path),
        auto_backup=config.backup.enabled,
        backup_dir=str(config.backup.backup_dir) if config.backup.enabled else None,
    )
    
    # Create analytics store (optional)
    analytics_store = None
    if config.analytics.enabled:
        try:
            from .infrastructure.analytics_store import AnalyticsStore
            analytics_store = AnalyticsStore(
                base_path=str(config.analytics.base_path),
                retention_days=config.analytics.retention_days,
            )
        except ImportError:
            # DuckDB not available, skip analytics
            pass
    
    # Create service
    service = DashboardService(
        repository=repository,
        analytics_store=analytics_store,
        rehydration_days=config.rehydration_window_days,
        max_query_history=config.max_query_history,
    )
    
    return service


__all__ = [
    "__version__",
    "ApplicationConfig",
    "get_config",
    "reset_config",
    "DomainEvent",
    "EventKind",
    "EventFilter",
    "EventRepository",
    "SQLiteEventRepository",
    "DashboardService",
    "DashboardState",
    "create_dashboard_service",
]


