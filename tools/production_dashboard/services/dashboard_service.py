"""
Dashboard Service Layer
=======================

Business logic for the production dashboard.

Responsibilities:
- Orchestrate repository and analytics operations
- Implement rehydration (rebuild state from events)
- Compute derived metrics and aggregations
- Handle background tasks (backups, exports)

Separation of Concerns:
- UI (Streamlit) → Dashboard Service → Repository → Storage
- UI is stateless; service provides all state from events
- Service can be unit-tested without Streamlit

Rehydration Strategy:
1. On startup, load last N days of events from repository
2. Replay events to rebuild in-memory state (query history, metrics)
3. Cache in st.session_state for performance
4. On process restart, state is identical (no data loss)
"""

import logging
from datetime import datetime, timedelta
from typing import List, Dict, Any, Optional
from collections import Counter, defaultdict
import numpy as np

from ..domain.events import DomainEvent, EventFilter, EventKind
from ..domain.repository import EventRepository
from ..infrastructure.analytics_store import AnalyticsStore


logger = logging.getLogger(__name__)


class DashboardState(Dict):
    """
    Reconstructed dashboard state from events.
    
    This is derived data; the events are the source of truth.
    If you kill the process, we rebuild this by replaying events.
    """
    
    def __init__(self):
        super().__init__()
        self.update({
            "query_history": [],
            "query_failures": [],
            "health_checks": [],
            "last_startup": None,
            "total_queries": 0,
            "successful_queries": 0,
            "failed_queries": 0,
            "model_usage": Counter(),
            "error_types": Counter(),
            "latencies": [],
        })


class DashboardService:
    """
    Core service for production dashboard.
    
    All state is derived from events. On restart, we rehydrate by:
    1. Query last N days of events
    2. Replay to rebuild state
    3. Return to UI layer
    """
    
    def __init__(
        self,
        repository: EventRepository,
        analytics_store: Optional[AnalyticsStore] = None,
        rehydration_days: int = 7,
        max_query_history: int = 1000,
    ):
        """
        Initialize dashboard service.
        
        Args:
            repository: Event repository for persistence
            analytics_store: Optional analytics store for fast aggregations
            rehydration_days: Days of history to load on startup
            max_query_history: Max query events to keep in memory
        """
        self.repository = repository
        self.analytics_store = analytics_store
        self.rehydration_days = rehydration_days
        self.max_query_history = max_query_history
        
        logger.info(f"DashboardService initialized (rehydration_days={rehydration_days})")
    
    def rehydrate(self) -> DashboardState:
        """
        Rebuild dashboard state from events.
        
        This is the magic: we replay events to reconstruct state.
        Call this on startup to recover from process restart.
        
        Returns:
            Fully populated DashboardState
        """
        logger.info("🔄 Starting rehydration from event store...")
        start_time = datetime.utcnow()
        
        # Query recent events
        since = datetime.utcnow() - timedelta(days=self.rehydration_days)
        events = self.repository.get_events_since(since, limit=10000)
        
        logger.info(f"📥 Loaded {len(events)} events from last {self.rehydration_days} days")
        
        # Replay events to rebuild state
        state = DashboardState()
        
        for event in reversed(events):  # Process chronologically
            self._apply_event_to_state(event, state)
        
        # Trim to max size
        if len(state["query_history"]) > self.max_query_history:
            state["query_history"] = state["query_history"][-self.max_query_history:]
        
        elapsed = (datetime.utcnow() - start_time).total_seconds()
        logger.info(f"✅ Rehydration complete in {elapsed:.2f}s")
        
        return state
    
    def _apply_event_to_state(self, event: DomainEvent, state: DashboardState) -> None:
        """Apply a single event to update state (event sourcing replay)"""
        
        if event.kind == EventKind.QUERY_EXECUTED:
            # Add to query history
            query_record = {
                "trace_id": str(event.trace_id),
                "timestamp": event.timestamp.isoformat(),
                "query": event.payload.get("query_text", ""),
                "response": event.payload.get("response_text", ""),
                "model_used": event.payload.get("model_used", "unknown"),
                "total_time_ms": event.payload.get("total_time_ms", 0),
                "context_passages": event.payload.get("context_passages", []),
                "personality_influence": event.payload.get("personality_influence"),
                "timings": {
                    "retrieval": event.payload.get("retrieval_time_ms", 0) / 1000,
                    "personality": event.payload.get("personality_time_ms", 0) / 1000,
                    "routing": event.payload.get("routing_time_ms", 0) / 1000,
                    "prompt": event.payload.get("prompt_time_ms", 0) / 1000,
                    "generation": event.payload.get("generation_time_ms", 0) / 1000,
                    "total": event.payload.get("total_time_ms", 0) / 1000,
                }
            }
            
            state["query_history"].append(query_record)
            state["total_queries"] += 1
            state["successful_queries"] += 1
            
            # Track model usage
            model = event.payload.get("model_used")
            if model:
                state["model_usage"][model] += 1
            
            # Track latency
            total_time = event.payload.get("total_time_ms")
            if total_time:
                state["latencies"].append(total_time)
        
        elif event.kind == EventKind.QUERY_FAILED:
            # Add to failure log
            failure_record = {
                "trace_id": str(event.trace_id),
                "timestamp": event.timestamp.isoformat(),
                "query": event.payload.get("query_text", ""),
                "error_type": event.payload.get("error_type", "UnknownError"),
                "error_message": event.payload.get("error_message", ""),
                "model_attempted": event.payload.get("model_attempted"),
            }
            
            state["query_failures"].append(failure_record)
            state["total_queries"] += 1
            state["failed_queries"] += 1
            
            # Track error types
            error_type = event.payload.get("error_type")
            if error_type:
                state["error_types"][error_type] += 1
        
        elif event.kind == EventKind.HEALTH_CHECK:
            # Track health checks
            health_record = {
                "trace_id": str(event.trace_id),
                "timestamp": event.timestamp.isoformat(),
                "component": event.payload.get("component_name", "unknown"),
                "status": event.payload.get("status", "unknown"),
                "response_time_ms": event.payload.get("response_time_ms"),
                "error_message": event.payload.get("error_message"),
            }
            
            state["health_checks"].append(health_record)
        
        elif event.kind == EventKind.SYSTEM_STARTUP:
            state["last_startup"] = event.timestamp.isoformat()
    
    def log_query_execution(
        self,
        query_text: str,
        response_text: str,
        model_used: str,
        timings: Dict[str, float],
        context_passages: List[Dict[str, Any]],
        personality_influence: Optional[Dict[str, Any]] = None,
        session_id: Optional[str] = None,
    ) -> DomainEvent:
        """
        Log a successful query execution.
        
        Returns:
            The created event
        """
        event = DomainEvent.query_executed(
            query_text=query_text,
            response_text=response_text,
            model_used=model_used,
            timings=timings,
            context_passages=context_passages,
            personality_influence=personality_influence,
            session_id=session_id,
        )
        
        self.repository.save_event(event)
        logger.info(f"✅ Logged query execution: {event.trace_id}")
        
        return event
    
    def log_query_failure(
        self,
        query_text: str,
        error: Exception,
        model_attempted: Optional[str] = None,
        elapsed_time_ms: Optional[float] = None,
        session_id: Optional[str] = None,
    ) -> DomainEvent:
        """
        Log a failed query execution.
        
        Returns:
            The created event
        """
        import traceback
        
        event = DomainEvent.query_failed(
            query_text=query_text,
            error_type=type(error).__name__,
            error_message=str(error),
            stack_trace=traceback.format_exc(),
            model_attempted=model_attempted,
            elapsed_time_ms=elapsed_time_ms,
            session_id=session_id,
            tags={"severity": "error"},
        )
        
        self.repository.save_event(event)
        logger.error(f"❌ Logged query failure: {event.trace_id}")
        
        return event
    
    def log_health_check(
        self,
        component_name: str,
        status: str,
        response_time_ms: Optional[float] = None,
        metadata: Optional[Dict[str, Any]] = None,
        error_message: Optional[str] = None,
    ) -> DomainEvent:
        """Log a health check result"""
        event = DomainEvent.health_check(
            component_name=component_name,
            status=status,
            response_time_ms=response_time_ms,
            metadata=metadata,
            error_message=error_message,
        )
        
        self.repository.save_event(event)
        logger.debug(f"🏥 Health check logged: {component_name} = {status}")
        
        return event
    
    def log_system_startup(
        self,
        version: str,
        components: List[str],
        startup_time_ms: float,
        config: Optional[Dict[str, Any]] = None,
    ) -> DomainEvent:
        """Log system startup"""
        event = DomainEvent.system_startup(
            version=version,
            components_initialized=components,
            startup_time_ms=startup_time_ms,
            config=config,
        )
        
        self.repository.save_event(event)
        logger.info(f"🚀 System startup logged: v{version}")
        
        return event
    
    def compute_metrics(
        self,
        start_time: Optional[datetime] = None,
        end_time: Optional[datetime] = None,
    ) -> Dict[str, Any]:
        """
        Compute aggregated metrics.
        
        If analytics_store is available, use fast columnar queries.
        Otherwise, compute from events in repository.
        """
        if self.analytics_store:
            # Fast path: query pre-aggregated Parquet data
            try:
                return self.analytics_store.query_metrics(start_time, end_time)
            except Exception as e:
                logger.warning(f"Analytics store query failed, falling back to events: {e}")
        
        # Slow path: compute from events
        return self._compute_metrics_from_events(start_time, end_time)
    
    def _compute_metrics_from_events(
        self,
        start_time: Optional[datetime] = None,
        end_time: Optional[datetime] = None,
    ) -> Dict[str, Any]:
        """Compute metrics by querying and aggregating events"""
        filters = EventFilter(
            kinds=[EventKind.QUERY_EXECUTED, EventKind.QUERY_FAILED],
            start_time=start_time,
            end_time=end_time,
            limit=10000,
        )
        
        events = self.repository.query_events(filters)
        
        successful = [e for e in events if e.kind == EventKind.QUERY_EXECUTED]
        failed = [e for e in events if e.kind == EventKind.QUERY_FAILED]
        
        total = len(events)
        
        # Latency stats
        latencies = [e.payload.get("total_time_ms", 0) for e in successful]
        
        metrics = {
            "total_queries": total,
            "successful_queries": len(successful),
            "failed_queries": len(failed),
            "success_rate": (len(successful) / total * 100) if total > 0 else 0,
            "mean_latency_ms": np.mean(latencies) if latencies else None,
            "p50_latency_ms": np.percentile(latencies, 50) if latencies else None,
            "p95_latency_ms": np.percentile(latencies, 95) if latencies else None,
            "p99_latency_ms": np.percentile(latencies, 99) if latencies else None,
            "model_usage": Counter([e.payload.get("model_used") for e in successful]),
            "error_types": Counter([e.payload.get("error_type") for e in failed]),
        }
        
        return metrics
    
    def export_events(
        self,
        output_path: str,
        format: str = "json",
        start_date: Optional[datetime] = None,
        end_date: Optional[datetime] = None,
    ) -> int:
        """Export events to file"""
        filters = EventFilter(
            start_time=start_date,
            end_time=end_date,
            limit=10000,
        ) if (start_date or end_date) else None
        
        count = self.repository.export_events(output_path, format, filters)
        logger.info(f"📤 Exported {count} events to {output_path}")
        
        return count
    
    def import_events(self, input_path: str, format: str = "json") -> int:
        """Import events from file"""
        count = self.repository.import_events(input_path, format)
        logger.info(f"📥 Imported {count} events from {input_path}")
        
        return count
    
    def create_backup(self, backup_path: Optional[str] = None) -> str:
        """Create database backup"""
        if backup_path is None:
            timestamp = datetime.utcnow().strftime("%Y%m%d_%H%M%S")
            backup_path = f"backups/events_{timestamp}.db"
        
        self.repository.create_backup(backup_path)
        logger.info(f"💾 Backup created: {backup_path}")
        
        return backup_path
    
    def get_health_status(self) -> Dict[str, Any]:
        """Get system health status"""
        repo_health = self.repository.health_check()
        
        health = {
            "repository": repo_health,
            "timestamp": datetime.utcnow().isoformat(),
        }
        
        if self.analytics_store:
            try:
                analytics_health = self.analytics_store.get_storage_stats()
                health["analytics"] = analytics_health
            except Exception as e:
                health["analytics"] = {"error": str(e)}
        
        return health

