"""
Event Sourcing Domain Models
=============================

All domain events are immutable, append-only records of state changes.
Events are the source of truth; current state is derived by replaying them.

Design Principles:
- Immutable: Events never change once persisted
- Complete: Events contain all data needed for reconstruction
- Versioned: Schema evolution is explicit via payload_version
- Traceable: Every event has a unique trace_id for correlation
"""

from datetime import datetime
from enum import Enum
from typing import Any, Dict, Optional, List
from uuid import UUID, uuid4

from pydantic import BaseModel, Field, ConfigDict


class EventKind(str, Enum):
    """Event type taxonomy for filtering and routing"""
    QUERY_EXECUTED = "query_executed"
    QUERY_FAILED = "query_failed"
    HEALTH_CHECK = "health_check"
    SYSTEM_STARTUP = "system_startup"
    METRICS_SNAPSHOT = "metrics_snapshot"
    EXPORT_REQUESTED = "export_requested"
    IMPORT_COMPLETED = "import_completed"
    BACKUP_CREATED = "backup_created"


class QueryExecutedPayload(BaseModel):
    """Payload for successful query execution"""
    model_config = ConfigDict(frozen=True)
    
    query_text: str = Field(..., description="User's input question")
    response_text: str = Field(..., description="Generated response")
    model_used: str = Field(..., description="LLM model (claude, gpt-4, etc.)")
    context_passages: List[Dict[str, Any]] = Field(default_factory=list, description="Retrieved RAG passages")
    
    # Performance metrics
    retrieval_time_ms: float = Field(..., ge=0)
    personality_time_ms: float = Field(..., ge=0)
    routing_time_ms: float = Field(..., ge=0)
    prompt_time_ms: float = Field(..., ge=0)
    generation_time_ms: float = Field(..., ge=0)
    total_time_ms: float = Field(..., ge=0)
    
    # Context
    personality_influence: Optional[Dict[str, Any]] = None
    session_id: Optional[str] = None


class QueryFailedPayload(BaseModel):
    """Payload for failed query execution"""
    model_config = ConfigDict(frozen=True)
    
    query_text: str
    error_type: str = Field(..., description="Exception class name")
    error_message: str = Field(..., description="Human-readable error")
    stack_trace: Optional[str] = None
    model_attempted: Optional[str] = None
    elapsed_time_ms: Optional[float] = Field(None, ge=0)
    session_id: Optional[str] = None


class HealthCheckPayload(BaseModel):
    """System health check results"""
    model_config = ConfigDict(frozen=True)
    
    component_name: str = Field(..., description="reasoning_engine, rag_system, etc.")
    status: str = Field(..., description="healthy, degraded, or error")
    response_time_ms: Optional[float] = Field(None, ge=0)
    metadata: Dict[str, Any] = Field(default_factory=dict)
    error_message: Optional[str] = None


class SystemStartupPayload(BaseModel):
    """System initialization event"""
    model_config = ConfigDict(frozen=True)
    
    version: str = Field(default="1.0.0")
    components_initialized: List[str] = Field(default_factory=list)
    startup_time_ms: float = Field(..., ge=0)
    config: Dict[str, Any] = Field(default_factory=dict)


class MetricsSnapshotPayload(BaseModel):
    """Periodic metrics aggregation"""
    model_config = ConfigDict(frozen=True)
    
    window_start: datetime
    window_end: datetime
    
    # Throughput
    total_queries: int = Field(..., ge=0)
    successful_queries: int = Field(..., ge=0)
    failed_queries: int = Field(..., ge=0)
    
    # Latency (milliseconds)
    p50_latency_ms: Optional[float] = Field(None, ge=0)
    p95_latency_ms: Optional[float] = Field(None, ge=0)
    p99_latency_ms: Optional[float] = Field(None, ge=0)
    mean_latency_ms: Optional[float] = Field(None, ge=0)
    
    # Reliability
    success_rate: float = Field(..., ge=0, le=100)
    error_rate: float = Field(..., ge=0, le=100)
    
    # Model distribution
    model_usage: Dict[str, int] = Field(default_factory=dict)


class ExportRequestedPayload(BaseModel):
    """Export operation metadata"""
    model_config = ConfigDict(frozen=True)
    
    format: str = Field(..., description="json, parquet, csv")
    start_date: Optional[datetime] = None
    end_date: Optional[datetime] = None
    event_kinds: Optional[List[str]] = None
    output_path: str


class DomainEvent(BaseModel):
    """
    Universal event container.
    
    All state mutations are captured as events. The event store is append-only;
    we never UPDATE or DELETE events. Current state = replay(events).
    
    Idempotency: Use deterministic trace_ids and INSERT OR IGNORE to prevent
    duplicates on retry.
    """
    model_config = ConfigDict(frozen=True)
    
    trace_id: UUID = Field(default_factory=uuid4, description="Unique event identifier")
    timestamp: datetime = Field(default_factory=datetime.utcnow, description="Event creation time (UTC)")
    
    actor: str = Field(default="system", description="Who/what triggered this event")
    kind: EventKind = Field(..., description="Event type for filtering")
    
    payload: Dict[str, Any] = Field(..., description="Event-specific data")
    payload_version: int = Field(default=1, description="Schema version for migration")
    
    # Correlation
    correlation_id: Optional[UUID] = Field(None, description="Link related events")
    causation_id: Optional[UUID] = Field(None, description="Parent event that caused this")
    
    # Metadata
    tags: Dict[str, str] = Field(default_factory=dict, description="Flexible key-value labels")
    
    @classmethod
    def query_executed(
        cls,
        query_text: str,
        response_text: str,
        model_used: str,
        timings: Dict[str, float],
        context_passages: List[Dict[str, Any]],
        personality_influence: Optional[Dict[str, Any]] = None,
        actor: str = "user",
        session_id: Optional[str] = None,
        tags: Optional[Dict[str, str]] = None,
    ) -> "DomainEvent":
        """Factory for query execution events"""
        payload = QueryExecutedPayload(
            query_text=query_text,
            response_text=response_text,
            model_used=model_used,
            retrieval_time_ms=timings.get("retrieval", 0) * 1000,
            personality_time_ms=timings.get("personality", 0) * 1000,
            routing_time_ms=timings.get("routing", 0) * 1000,
            prompt_time_ms=timings.get("prompt", 0) * 1000,
            generation_time_ms=timings.get("generation", 0) * 1000,
            total_time_ms=timings.get("total", 0) * 1000,
            context_passages=context_passages,
            personality_influence=personality_influence,
            session_id=session_id,
        )
        
        return cls(
            kind=EventKind.QUERY_EXECUTED,
            actor=actor,
            payload=payload.model_dump(),
            tags=tags or {},
        )
    
    @classmethod
    def query_failed(
        cls,
        query_text: str,
        error_type: str,
        error_message: str,
        stack_trace: Optional[str] = None,
        model_attempted: Optional[str] = None,
        elapsed_time_ms: Optional[float] = None,
        actor: str = "user",
        session_id: Optional[str] = None,
        tags: Optional[Dict[str, str]] = None,
    ) -> "DomainEvent":
        """Factory for failed query events"""
        payload = QueryFailedPayload(
            query_text=query_text,
            error_type=error_type,
            error_message=error_message,
            stack_trace=stack_trace,
            model_attempted=model_attempted,
            elapsed_time_ms=elapsed_time_ms,
            session_id=session_id,
        )
        
        return cls(
            kind=EventKind.QUERY_FAILED,
            actor=actor,
            payload=payload.model_dump(),
            tags=tags or {"severity": "error"},
        )
    
    @classmethod
    def health_check(
        cls,
        component_name: str,
        status: str,
        response_time_ms: Optional[float] = None,
        metadata: Optional[Dict[str, Any]] = None,
        error_message: Optional[str] = None,
        actor: str = "system",
        tags: Optional[Dict[str, str]] = None,
    ) -> "DomainEvent":
        """Factory for health check events"""
        payload = HealthCheckPayload(
            component_name=component_name,
            status=status,
            response_time_ms=response_time_ms,
            metadata=metadata or {},
            error_message=error_message,
        )
        
        return cls(
            kind=EventKind.HEALTH_CHECK,
            actor=actor,
            payload=payload.model_dump(),
            tags=tags or {},
        )
    
    @classmethod
    def system_startup(
        cls,
        version: str,
        components_initialized: List[str],
        startup_time_ms: float,
        config: Optional[Dict[str, Any]] = None,
        actor: str = "system",
        tags: Optional[Dict[str, str]] = None,
    ) -> "DomainEvent":
        """Factory for system startup events"""
        payload = SystemStartupPayload(
            version=version,
            components_initialized=components_initialized,
            startup_time_ms=startup_time_ms,
            config=config or {},
        )
        
        return cls(
            kind=EventKind.SYSTEM_STARTUP,
            actor=actor,
            payload=payload.model_dump(),
            tags=tags or {},
        )
    
    @classmethod
    def metrics_snapshot(
        cls,
        window_start: datetime,
        window_end: datetime,
        total_queries: int,
        successful_queries: int,
        failed_queries: int,
        p50_latency_ms: Optional[float] = None,
        p95_latency_ms: Optional[float] = None,
        p99_latency_ms: Optional[float] = None,
        mean_latency_ms: Optional[float] = None,
        model_usage: Optional[Dict[str, int]] = None,
        actor: str = "system",
        tags: Optional[Dict[str, str]] = None,
    ) -> "DomainEvent":
        """Factory for metrics snapshot events"""
        success_rate = (successful_queries / total_queries * 100) if total_queries > 0 else 0
        error_rate = (failed_queries / total_queries * 100) if total_queries > 0 else 0
        
        payload = MetricsSnapshotPayload(
            window_start=window_start,
            window_end=window_end,
            total_queries=total_queries,
            successful_queries=successful_queries,
            failed_queries=failed_queries,
            p50_latency_ms=p50_latency_ms,
            p95_latency_ms=p95_latency_ms,
            p99_latency_ms=p99_latency_ms,
            mean_latency_ms=mean_latency_ms,
            success_rate=success_rate,
            error_rate=error_rate,
            model_usage=model_usage or {},
        )
        
        return cls(
            kind=EventKind.METRICS_SNAPSHOT,
            actor=actor,
            payload=payload.model_dump(),
            tags=tags or {},
        )


class EventFilter(BaseModel):
    """Query filter for event retrieval"""
    
    kinds: Optional[List[EventKind]] = None
    actor: Optional[str] = None
    start_time: Optional[datetime] = None
    end_time: Optional[datetime] = None
    tags: Optional[Dict[str, str]] = None
    limit: int = Field(default=1000, ge=1, le=10000)
    offset: int = Field(default=0, ge=0)
    order_by: str = Field(default="timestamp", description="timestamp or trace_id")
    ascending: bool = Field(default=False, description="Sort order")


