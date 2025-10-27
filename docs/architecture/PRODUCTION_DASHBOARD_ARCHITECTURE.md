# Production Dashboard - Architecture Deep Dive

This document provides a comprehensive architectural overview of the event-sourced production dashboard.

## 🏗️ System Architecture

### High-Level Overview

```
┌────────────────────────────────────────────────────────────────┐
│                      Client Browser                             │
│                    (http://localhost:8501)                      │
└───────────────────────────┬────────────────────────────────────┘
                            │ HTTP
                            ▼
┌────────────────────────────────────────────────────────────────┐
│                      Streamlit Server                           │
│                                                                  │
│  ┌──────────────────────────────────────────────────────────┐ │
│  │                   app.py (UI Layer)                       │ │
│  │  - Stateless views                                        │ │
│  │  - No persistent state in st.session_state               │ │
│  │  - Rehydration on startup                                │ │
│  └────────────────────────┬─────────────────────────────────┘ │
│                            │                                     │
│  ┌────────────────────────▼─────────────────────────────────┐ │
│  │          DashboardService (Service Layer)                 │ │
│  │  - Rehydration logic                                      │ │
│  │  - Event logging                                          │ │
│  │  - Metrics computation                                    │ │
│  │  - Export/Import/Backup orchestration                    │ │
│  └────────────────────────┬─────────────────────────────────┘ │
│                            │                                     │
└────────────────────────────┼─────────────────────────────────────┘
                             │
                ┌────────────┴────────────┐
                ▼                         ▼
┌──────────────────────────┐  ┌──────────────────────────┐
│   EventRepository        │  │   AnalyticsStore         │
│   (SQLite WAL)           │  │   (DuckDB + Parquet)     │
│                          │  │                          │
│  ┌───────────────────┐  │  │  ┌───────────────────┐  │
│  │   events table    │  │  │  │ Parquet files     │  │
│  │   (append-only)   │  │  │  │ (partitioned)     │  │
│  │                   │  │  │  │                   │  │
│  │ - trace_id (PK)   │  │  │  │ year=2025/        │  │
│  │ - timestamp       │  │  │  │   month=01/       │  │
│  │ - kind            │  │  │  │     day=22/       │  │
│  │ - payload (JSON)  │  │  │  │       events.pq   │  │
│  │ - actor           │  │  │  │                   │  │
│  │ - tags            │  │  │  │                   │  │
│  └───────────────────┘  │  │  └───────────────────┘  │
│                          │  │                          │
│  WAL Mode:               │  │  Columnar Storage:       │
│  - Concurrent reads      │  │  - Fast aggregations     │
│  - Single writer         │  │  - Date partitioning     │
│  - Crash recovery        │  │  - Compression (ZSTD)    │
└──────────────────────────┘  └──────────────────────────┘
         │                              │
         ▼                              ▼
    events.db                   analytics/year=.../
    events.db-wal                (Parquet files)
    events.db-shm
```

## 📦 Module Structure

### Directory Layout

```
tools/production_dashboard/
├── __init__.py              # Package entry point, factory functions
├── config.py                # Configuration management (Pydantic models)
├── app.py                   # Streamlit UI (stateless)
│
├── domain/                  # Domain layer (business logic)
│   ├── __init__.py
│   ├── events.py            # Event models (Pydantic)
│   └── repository.py        # Repository interface (ABC)
│
├── infrastructure/          # Infrastructure layer (storage)
│   ├── __init__.py
│   ├── sqlite_repository.py # SQLite implementation
│   └── analytics_store.py   # DuckDB/Parquet analytics
│
├── services/                # Service layer (orchestration)
│   ├── __init__.py
│   └── dashboard_service.py # Business logic, rehydration
│
├── README.md                # Full documentation
├── QUICKSTART.md            # Quick start guide
├── ARCHITECTURE.md          # This file
└── requirements.txt         # Python dependencies
```

## 🎯 Design Patterns

### 1. Event Sourcing

**Intent**: Store all state changes as immutable events. Current state is derived by replaying events.

**Implementation**:
- All mutations create a `DomainEvent`
- Events are persisted to append-only log
- State is computed by replaying: `state = reduce(apply_event, events, initial_state)`

**Benefits**:
- Complete audit trail (who did what when)
- Time travel (replay to any point in time)
- Debugging (inspect event log to understand system behavior)
- No data loss (events survive crashes)

**Trade-offs**:
- Storage grows over time (need retention policies)
- Initial load requires replay (mitigated by snapshots)
- More complex than CRUD (but more powerful)

**Code Example**:
```python
# Traditional CRUD (state lost on crash)
state.query_count += 1  # ❌

# Event sourcing (durable, auditable)
event = DomainEvent.query_executed(...)
repository.save_event(event)  # ✅
```

### 2. Repository Pattern

**Intent**: Abstract data access behind an interface. Domain logic depends on interface, not implementation.

**Implementation**:
- `EventRepository` is an abstract base class (ABC)
- `SQLiteEventRepository` is concrete implementation
- Service layer depends on `EventRepository` interface

**Benefits**:
- Testability (mock repository in tests)
- Flexibility (swap SQLite → Postgres without changing domain)
- Centralized data access logic
- Type safety (explicit method signatures)

**Trade-offs**:
- Additional abstraction layer
- More files/classes to maintain

**Code Example**:
```python
# Domain depends on interface
class DashboardService:
    def __init__(self, repository: EventRepository):
        self.repository = repository  # Any implementation

# Infrastructure provides implementation
class SQLiteEventRepository(EventRepository):
    def save_event(self, event: DomainEvent) -> bool:
        # SQLite-specific code
```

### 3. Separation of Concerns

**Intent**: Each layer has a single responsibility and depends only on layers below.

**Layers**:
1. **UI (app.py)**: Presentation logic, user input, visualization
2. **Service (dashboard_service.py)**: Business logic, orchestration
3. **Domain (events.py, repository.py)**: Core models and interfaces
4. **Infrastructure (sqlite_repository.py)**: Storage implementation

**Dependencies**:
- UI → Service → Domain ← Infrastructure
- UI never talks directly to infrastructure
- Domain is pure (no external dependencies)

**Benefits**:
- Testable (test each layer independently)
- Maintainable (changes in one layer don't affect others)
- Portable (swap infrastructure without changing domain)

### 4. CQRS (Command Query Responsibility Segregation)

**Intent**: Separate read and write models for performance and scalability.

**Implementation**:
- **Write model**: Events stored in SQLite (optimized for writes)
- **Read model**: Parquet files in DuckDB (optimized for reads/analytics)

**Flow**:
1. Write event to SQLite (fast, transactional)
2. Periodically export to Parquet (batch operation)
3. Query Parquet for analytics (fast aggregations)

**Benefits**:
- Optimized for both writes and reads
- Analytics don't impact transactional performance
- Can scale read and write independently

**Trade-offs**:
- Eventual consistency (Parquet lags behind SQLite)
- More complex (two storage systems)

### 5. Dependency Injection

**Intent**: Pass dependencies as constructor arguments rather than creating them internally.

**Implementation**:
```python
# Factory creates dependencies
def create_dashboard_service(config: ApplicationConfig) -> DashboardService:
    repository = SQLiteEventRepository(config.database.db_path)
    analytics = AnalyticsStore(config.analytics.base_path)
    
    # Inject dependencies
    return DashboardService(repository, analytics)
```

**Benefits**:
- Testable (inject mocks)
- Flexible (inject different implementations)
- Explicit dependencies (no hidden coupling)

## 🔄 Data Flow

### Write Path: Logging an Event

```
1. User executes query in UI
   │
   ▼
2. app.py calls service.log_query_execution(...)
   │
   ▼
3. DashboardService creates DomainEvent
   │
   ▼
4. service.repository.save_event(event)
   │
   ▼
5. SQLiteEventRepository.save_event()
   │
   ├─► BEGIN IMMEDIATE TRANSACTION
   ├─► INSERT OR IGNORE INTO events (...)
   ├─► COMMIT
   │
   ▼
6. Event persisted to SQLite (durable)
   │
   ▼
7. (Optional) Export to Parquet for analytics
```

### Read Path: Rehydration

```
1. Dashboard starts (or user clicks "Rehydrate")
   │
   ▼
2. app.py calls service.rehydrate()
   │
   ▼
3. DashboardService queries repository
   │
   ▼
4. repository.get_events_since(last_7_days)
   │
   ▼
5. SQLiteEventRepository.query_events()
   │
   ├─► SELECT * FROM events
   │    WHERE timestamp >= ?
   │    ORDER BY timestamp DESC
   │    LIMIT 10000
   │
   ▼
6. Events returned as DomainEvent objects
   │
   ▼
7. service._apply_event_to_state() for each event
   │
   ▼
8. DashboardState reconstructed
   │
   ▼
9. State cached in st.session_state
   │
   ▼
10. UI displays state (query history, metrics, etc.)
```

### Read Path: Analytics Query

```
1. User views "Metrics & Analytics" page
   │
   ▼
2. app.py calls service.compute_metrics()
   │
   ▼
3. If analytics_store available:
   │
   ├─► analytics_store.query_metrics()
   │   │
   │   ├─► Find Parquet files in date range
   │   │
   │   ├─► DuckDB: SELECT ... FROM read_parquet([...])
   │   │            WHERE timestamp >= ?
   │   │            GROUP BY model_used
   │   │
   │   └─► Fast columnar scan (only read needed columns)
   │
   └─► Return aggregated metrics
   │
   ▼
4. UI displays metrics (charts, tables)
```

## 🗄️ Data Models

### DomainEvent

The core event structure:

```python
DomainEvent(
    trace_id: UUID,           # Unique event ID
    timestamp: datetime,      # When event occurred (UTC)
    actor: str,               # Who/what triggered event
    kind: EventKind,          # Event type (query_executed, etc.)
    payload: Dict[str, Any],  # Event-specific data
    payload_version: int,     # Schema version (for migration)
    correlation_id: UUID,     # Group related events
    causation_id: UUID,       # Parent event that caused this
    tags: Dict[str, str],     # Flexible metadata
)
```

### Event Kinds

```python
class EventKind(str, Enum):
    QUERY_EXECUTED = "query_executed"    # Successful query
    QUERY_FAILED = "query_failed"        # Failed query
    HEALTH_CHECK = "health_check"        # Component health check
    SYSTEM_STARTUP = "system_startup"    # System initialization
    METRICS_SNAPSHOT = "metrics_snapshot" # Periodic metrics
    EXPORT_REQUESTED = "export_requested" # Data export
    IMPORT_COMPLETED = "import_completed" # Data import
    BACKUP_CREATED = "backup_created"    # Backup operation
```

### Payload Schemas

Each event kind has a specific payload schema:

**QueryExecutedPayload**:
```python
{
    "query_text": str,
    "response_text": str,
    "model_used": str,
    "retrieval_time_ms": float,
    "personality_time_ms": float,
    "routing_time_ms": float,
    "prompt_time_ms": float,
    "generation_time_ms": float,
    "total_time_ms": float,
    "context_passages": List[Dict],
    "personality_influence": Dict,
    "session_id": Optional[str],
}
```

**QueryFailedPayload**:
```python
{
    "query_text": str,
    "error_type": str,
    "error_message": str,
    "stack_trace": Optional[str],
    "model_attempted": Optional[str],
    "elapsed_time_ms": Optional[float],
    "session_id": Optional[str],
}
```

### DashboardState

Derived state (computed from events):

```python
DashboardState = {
    "query_history": List[Dict],     # All queries
    "query_failures": List[Dict],    # Failed queries
    "health_checks": List[Dict],     # Health check results
    "last_startup": Optional[str],   # Last startup timestamp
    "total_queries": int,            # Count of all queries
    "successful_queries": int,       # Count of successful
    "failed_queries": int,           # Count of failed
    "model_usage": Counter,          # Queries per model
    "error_types": Counter,          # Errors by type
    "latencies": List[float],        # All latencies
}
```

## 🔒 Concurrency & Transactions

### SQLite WAL Mode

**Write-Ahead Logging** allows concurrent reads and writes:

```
┌─────────────┐     ┌─────────────┐     ┌─────────────┐
│   Reader 1  │     │   Reader 2  │     │   Writer    │
└──────┬──────┘     └──────┬──────┘     └──────┬──────┘
       │                   │                   │
       │ Read              │ Read              │ Write
       ▼                   ▼                   ▼
┌────────────────────────────────────────────────────┐
│                   SQLite Database                   │
│                                                     │
│  ┌──────────────┐              ┌──────────────┐   │
│  │  Main DB     │◄─────────────┤  WAL File    │   │
│  │  (events.db) │              │ (events.db-wal)  │
│  │              │              │              │   │
│  │ Readers read │              │ Writer writes│   │
│  │ from here    │              │ to here      │   │
│  └──────────────┘              └──────────────┘   │
│         ▲                             │            │
│         │      Checkpoint              │            │
│         └─────────────────────────────┘            │
└────────────────────────────────────────────────────┘
```

**Benefits**:
- Readers don't block writers
- Writers don't block readers
- Atomic commits
- Crash recovery (replay WAL on startup)

**Configuration**:
```python
conn.execute("PRAGMA journal_mode=WAL")      # Enable WAL
conn.execute("PRAGMA synchronous=FULL")      # Crash-safe
conn.execute("PRAGMA wal_autocheckpoint=1000") # Checkpoint every 1000 pages
```

### Transaction Isolation

All writes use `BEGIN IMMEDIATE`:

```python
@contextmanager
def _transaction(self):
    conn.execute("BEGIN IMMEDIATE")  # Lock immediately
    try:
        yield conn
        conn.execute("COMMIT")
    except:
        conn.execute("ROLLBACK")
        raise
```

**Why IMMEDIATE**:
- Prevents write conflicts (locks early)
- Fails fast if another writer active
- Better for high-write workloads

### Idempotency

Events are idempotent using `trace_id`:

```sql
INSERT OR IGNORE INTO events (trace_id, ...)
VALUES (?, ...)
```

If `trace_id` already exists, insert is skipped (no error).

**Benefits**:
- Retry-safe (network failures, crashes)
- No duplicate events
- Deterministic behavior

## 📊 Analytics Architecture

### Two-Tier Storage

```
┌──────────────────────────────────────────────────────────┐
│                    OLTP (Writes)                          │
│                                                            │
│  ┌──────────────────────────────────────────────────┐   │
│  │           SQLite Events Table                     │   │
│  │  - Optimized for INSERT                          │   │
│  │  - Row-based storage                             │   │
│  │  - Indexed on timestamp, kind, actor             │   │
│  └──────────────────────────────────────────────────┘   │
└────────────────────────┬───────────────────────────────────┘
                         │
                         │ Periodic Export
                         ▼
┌──────────────────────────────────────────────────────────┐
│                   OLAP (Analytics)                        │
│                                                            │
│  ┌──────────────────────────────────────────────────┐   │
│  │           Parquet Files (Partitioned)             │   │
│  │  - Optimized for SELECT, GROUP BY, aggregate     │   │
│  │  - Columnar storage (only read needed columns)   │   │
│  │  - Compressed (ZSTD, 10x smaller than JSON)      │   │
│  │  - Partitioned by date (filter without full scan)│   │
│  └──────────────────────────────────────────────────┘   │
│                         │                                  │
│                         ▼                                  │
│  ┌──────────────────────────────────────────────────┐   │
│  │              DuckDB Query Engine                  │   │
│  │  - SQL interface                                  │   │
│  │  - Parallel execution (all CPU cores)            │   │
│  │  - Projection pushdown (skip columns)            │   │
│  │  - Filter pushdown (skip partitions)             │   │
│  └──────────────────────────────────────────────────┘   │
└──────────────────────────────────────────────────────────┘
```

### Partitioning Strategy

```
data/production/analytics/
├── year=2025/
│   ├── month=01/
│   │   ├── day=20/
│   │   │   └── events.parquet
│   │   ├── day=21/
│   │   │   └── events.parquet
│   │   └── day=22/
│   │       └── events.parquet
│   └── month=02/
│       └── ...
└── archive/  (older than retention_days)
    └── year=2024/
        └── ...
```

**Query optimization**:
```sql
-- Only scans day=22 partition (skips others)
SELECT COUNT(*)
FROM read_parquet('data/*/year=2025/month=01/day=22/*.parquet')
WHERE kind = 'query_executed';

-- Parallel scan across multiple days
SELECT model_used, COUNT(*)
FROM read_parquet('data/*/year=2025/month=01/**/*.parquet')
GROUP BY model_used;
```

## 🔐 Security Considerations

### Data Classification

| Field | Type | PII? | Retention |
|-------|------|------|-----------|
| `query_text` | Payload | ⚠️ Possible | 90 days |
| `response_text` | Payload | ⚠️ Possible | 90 days |
| `error_message` | Payload | ⚠️ Possible | 90 days |
| `timestamp` | Metadata | ✅ No | Indefinite |
| `model_used` | Metadata | ✅ No | Indefinite |
| `latency` | Metrics | ✅ No | Indefinite |
| `trace_id` | ID | ✅ No | Indefinite |

### Mitigation Strategies

1. **Hash sensitive fields**:
```python
import hashlib

query_hash = hashlib.sha256(query_text.encode()).hexdigest()
event.payload["query_hash"] = query_hash  # Store hash instead
```

2. **Retention policies**:
```python
# Delete events older than 90 days
DELETE FROM events WHERE timestamp < datetime('now', '-90 days');
```

3. **Access control**:
- Dashboard behind authentication (OAuth, SAML)
- Role-based access control (admin, viewer)
- Audit log of dashboard access

4. **Encryption at rest**:
- Encrypt SQLite file with LUKS/dm-crypt
- Encrypt Parquet files with customer-managed keys

## 🚀 Scaling Strategies

### Vertical Scaling (Single Instance)

1. **Larger SQLite cache**:
```python
conn.execute("PRAGMA cache_size=-100000")  # 100 MB
```

2. **Batch writes**:
```python
# Instead of 100 individual writes
for event in events:
    repo.save_event(event)  # 100 transactions

# Use batch write
repo.save_events_batch(events)  # 1 transaction
```

3. **Async Parquet export**:
```python
# Export in background thread
threading.Thread(target=export_to_parquet, daemon=True).start()
```

### Horizontal Scaling (Multi-Instance)

1. **Shared SQLite** (NFS/EFS):
```
┌────────────┐     ┌────────────┐
│ Instance 1 │     │ Instance 2 │
└──────┬─────┘     └──────┬─────┘
       │                  │
       └────────┬─────────┘
                │
                ▼
        ┌──────────────┐
        │ SQLite on NFS│
        └──────────────┘
```

2. **Postgres migration**:
```python
# Swap repository implementation
repository = PostgresEventRepository(connection_string)
service = DashboardService(repository)
```

3. **Read replicas**:
```
┌─────────────┐
│ Primary DB  │◄─────── Writes
│ (read/write)│
└──────┬──────┘
       │ Replication
       ├──────────────┬──────────────┐
       ▼              ▼              ▼
┌──────────┐   ┌──────────┐   ┌──────────┐
│Replica 1 │   │Replica 2 │   │Replica 3 │
│(read-only│   │(read-only│   │(read-only│
└──────────┘   └──────────┘   └──────────┘
     ▲              ▲              ▲
     │              │              │
     └──────────────┴──────────────┘
           Dashboard reads
```

## 🧪 Testing Strategy

### Unit Tests

```python
def test_event_creation():
    event = DomainEvent.query_executed(
        query_text="test",
        response_text="response",
        model_used="claude",
        timings={"total": 1.0},
        context_passages=[],
    )
    
    assert event.kind == EventKind.QUERY_EXECUTED
    assert event.payload["query_text"] == "test"

def test_repository_idempotency():
    repo = SQLiteEventRepository(":memory:")
    event = DomainEvent.query_executed(...)
    
    # First save
    assert repo.save_event(event) == True
    
    # Second save (duplicate trace_id)
    assert repo.save_event(event) == False  # Idempotent
```

### Integration Tests

```python
def test_rehydration():
    service = create_dashboard_service()
    
    # Log some events
    service.log_query_execution(...)
    service.log_query_failure(...)
    
    # Rehydrate
    state = service.rehydrate()
    
    assert state["total_queries"] == 2
    assert state["successful_queries"] == 1
    assert state["failed_queries"] == 1
```

### Kill-and-Restore Test

```bash
# Automated test
./test_restart_safety.sh

# Manual test
streamlit run app.py &  # Start
# Execute queries
kill %1  # Kill
streamlit run app.py &  # Restart
# Verify state identical
```

## 📚 References

- [Event Sourcing - Martin Fowler](https://martinfowler.com/eaaDev/EventSourcing.html)
- [CQRS - Microsoft Docs](https://learn.microsoft.com/en-us/azure/architecture/patterns/cqrs)
- [SQLite WAL Mode](https://sqlite.org/wal.html)
- [DuckDB Parquet](https://duckdb.org/docs/data/parquet)
- [Repository Pattern - Martin Fowler](https://martinfowler.com/eaaCatalog/repository.html)
- [12-Factor App](https://12factor.net/)

---

**Questions or suggestions?** Open an issue or submit a PR!

