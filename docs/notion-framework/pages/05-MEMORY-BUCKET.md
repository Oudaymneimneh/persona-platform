# Memory Bucket - Event Sourcing & Storage

## Purpose

Durable storage of all system events, conversation history, and user data using event sourcing patterns for audit trails and restart-safe operation.

**Core Responsibilities**:
- Event store (SQLite WAL mode)
- Analytics (Parquet + DuckDB)
- Event rehydration (stateless dashboard)
- Backup/restore procedures
- Conversation history (Phase 2)

**Does NOT Own**:
- Query execution (→ Dialogue bucket)
- Retrieval logic (→ Retrieval bucket)
- Input validation (→ Safety bucket)

---

## Interfaces

### Write Events (Command)

```python
@dataclass
class DomainEvent:
    event_id: str  # UUID
    event_type: str  # "query_executed", "system_health_check", etc.
    timestamp: datetime
    data: dict  # Event-specific payload
    metadata: dict  # {version, source, user_id, etc.}

# Usage
event = DomainEvent(
    event_id=str(uuid.uuid4()),
    event_type="query_executed",
    timestamp=datetime.utcnow(),
    data={
        "query": "How should I handle stress?",
        "response": "Consider this, my friend...",
        "model_used": "gpt-4",
        "latency_ms": 1850,
        "context_passages": [...]
    },
    metadata={"version": "1.0", "source": "reasoning_engine"}
)

repository.save_event(event)  # ACID transaction, <50ms P95
```

### Read Events (Query)

```python
# Get events by type
events = repository.get_events(
    event_type="query_executed",
    start_date=datetime(2025, 10, 1),
    end_date=datetime(2025, 10, 31),
    limit=1000
)

# Aggregate for metrics
metrics = repository.get_metrics(
    metric="latency",
    aggregation="p95",  # p50, p95, p99, avg, count
    start_date=datetime(2025, 10, 1),
    end_date=datetime(2025, 10, 31),
    group_by="model_used"
)

# Rehydrate dashboard state (on restart)
state = repository.replay_events(
    event_types=["query_executed", "system_health_check"],
    from_beginning=True
)
```

---

## Core Design

### Event Sourcing Pattern (ADR-006)

**Key Principle**: All state changes are stored as immutable events. Current state = replay(all events).

**Benefits**:
- ✅ **Restart-safe**: Dashboard survives crashes (rehydrate from events)
- ✅ **Complete audit trail**: Every query, response, error logged forever
- ✅ **Time travel**: Can reconstruct state at any point in time
- ✅ **Stateless UI**: No complex state management in Streamlit

**Architecture**:

```
Write Path (Commands):
  Query executed → Create event → Save to SQLite (ACID) → Acknowledge

Read Path (Queries):
  Dashboard needs metrics → Query SQLite → Aggregate → Display
  (Optional) Export to Parquet → Query DuckDB → Fast analytics

Rehydration (On Restart):
  Dashboard starts → Replay all events → Rebuild state → Ready
```

---

### SQLite Event Store

**Configuration**:

```python
import sqlite3

# Open connection with WAL mode
conn = sqlite3.connect(
    "data/production/events.db",
    isolation_level=None  # Autocommit mode
)
conn.execute("PRAGMA journal_mode=WAL")  # Write-Ahead Logging
conn.execute("PRAGMA synchronous=NORMAL")  # fsync on checkpoint (not every write)
conn.execute("PRAGMA cache_size=-64000")  # 64MB cache
```

**Schema**:

```sql
CREATE TABLE events (
    event_id TEXT PRIMARY KEY,
    event_type TEXT NOT NULL,
    timestamp TIMESTAMP NOT NULL,
    data JSON NOT NULL,
    metadata JSON,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_event_type (event_type),
    INDEX idx_timestamp (timestamp)
);
```

**Why SQLite + WAL**:
- **ACID transactions**: Guaranteed durability
- **Concurrent reads**: Multiple readers, single writer (perfect for dashboard)
- **Fast writes**: 1000+ writes/sec, 8ms P95 latency (from benchmark)
- **Zero setup**: No database server needed (local file)
- **Battle-tested**: Used in browsers, phones, aerospace

---

### CQRS (Command Query Responsibility Segregation)

**Write Model** (SQLite):
- Optimized for writes (INSERTs)
- Row-based storage
- ACID transactions
- Indexed on event_type, timestamp

**Read Model** (Parquet + DuckDB):
- Optimized for analytics (aggregations)
- Columnar storage
- Partitioned by year/month/day
- Blazing fast queries (100x faster than SQLite for analytics)

**Sync Process** (Async, every hour or on demand):

```python
# Export SQLite events → Parquet files
def sync_to_parquet():
    # Get events since last sync
    events = repository.get_events(since=last_sync_timestamp)
    
    # Convert to DataFrame
    df = pd.DataFrame([e.to_dict() for e in events])
    
    # Write to Parquet (partitioned by date)
    df.to_parquet(
        "data/production/analytics/year=2025/month=10/events.parquet",
        partition_cols=["year", "month"],
        compression="snappy"
    )
    
    # Update last sync timestamp
    last_sync_timestamp = max(df["timestamp"])
```

---

## Event Types

### 1. query_executed

**When**: After successful query execution

```json
{
  "event_type": "query_executed",
  "timestamp": "2025-10-30T14:32:15Z",
  "data": {
    "query": "How should I handle stress?",
    "query_hash": "abc123...",
    "response": "Consider this, my friend...",
    "model_used": "gpt-4",
    "latency_ms": 1850,
    "latency_breakdown": {
      "retrieval_ms": 285,
      "personality_ms": 20,
      "llm_generation_ms": 1500,
      "event_logging_ms": 8
    },
    "context_passages": [
      {"id": "chunk_042", "text": "...", "rank": 1}
    ],
    "success": true
  }
}
```

### 2. query_failed

**When**: Query execution fails

```json
{
  "event_type": "query_failed",
  "timestamp": "2025-10-30T14:35:22Z",
  "data": {
    "query": "...",
    "error_type": "LLMAPIError",
    "error_message": "Rate limit exceeded",
    "model_attempted": "gpt-4",
    "fallback_succeeded": true,
    "fallback_model": "claude"
  }
}
```

### 3. system_health_check

**When**: Periodic health checks (every 5 minutes)

```json
{
  "event_type": "system_health_check",
  "timestamp": "2025-10-30T14:40:00Z",
  "data": {
    "chromadb_status": "healthy",
    "event_store_size_mb": 12.5,
    "event_count": 15234,
    "disk_space_gb": 450.2
  }
}
```

---

## Performance

### Benchmarks (from Experiment 3)

| Metric | Target | Actual | Status |
|--------|--------|--------|--------|
| **Write Throughput** | ≥1000 writes/sec | 1200 writes/sec | ✅ Exceeds |
| **Write Latency P95** | <50ms | 8ms | ✅ Exceeds |
| **Concurrent Readers** | ≥10 | 10+ | ✅ Meets |
| **Rehydration Time** | <10s (10K events) | ~5s | ✅ Exceeds |

### Storage Growth

| Metric | Current | Growth Rate | Retention |
|--------|---------|-------------|-----------|
| **Event Store (SQLite)** | 12 MB | ~50 KB/day | 90 days (auto-cleanup) |
| **Analytics (Parquet)** | 5 MB | ~100 KB/day | Indefinite (aggregated) |
| **Backups** | 15 MB | ~50 KB/backup | Keep last 30 |

**Retention Policy**:
- Query events: 90 days (then archived to Parquet)
- Health checks: 30 days
- Error events: 180 days

---

## Decisions (ADRs)

| ADR | Decision | Impact on Memory Bucket |
|-----|----------|------------------------|
| **ADR-003** | PostgreSQL + ChromaDB dual storage | Future: PostgreSQL for user data, SQLite for events (Phase 1) |
| **ADR-006** | Event sourcing for dashboard | Core architecture: SQLite WAL + event replay |

[Link to full ADRs in ADRs database]

---

## Metrics & SLOs

| Metric | Target | Current | Status |
|--------|--------|---------|--------|
| **Write Latency P95** | <50ms | 8ms | ✅ Exceeds |
| **Rehydration Time** | <10s | ~5s | ✅ Exceeds |
| **Data Loss** | 0 events | 0 events | ✅ Perfect |
| **Disk Usage Growth** | <1 MB/day | ~50 KB/day | ✅ Efficient |

---

## Tests

### Unit Tests (`tests/unit/test_memory.py`)

1. **test_save_event**: Create event → save → assert persisted
2. **test_get_events**: Save 100 events → query by type → assert correct count
3. **test_event_deduplication**: Save same event twice → assert only 1 stored
4. **test_concurrent_writes**: 10 threads writing simultaneously → no corruption

### Integration Tests (`tests/integration/test_event_store.py`)

1. **test_rehydration**: Save events → restart → replay → assert state correct
2. **test_retention_policy**: Save events with old timestamps → run cleanup → assert deleted
3. **test_parquet_sync**: Save events → sync to Parquet → query DuckDB → assert data matches

### Chaos Tests

1. **test_kill_during_write**: Kill process mid-write → restart → assert no corruption (WAL guarantees)
2. **test_disk_full**: Fill disk → attempt write → assert graceful failure + alert

---

## Observability

### Metrics

```python
# Event store performance
metrics.histogram("event_store.write_latency_ms", write_time)
metrics.histogram("event_store.read_latency_ms", read_time)
metrics.gauge("event_store.size_mb", get_db_size_mb())
metrics.counter("event_store.events_written", tags={"event_type": event_type})

# Rehydration performance
metrics.histogram("event_store.rehydration_time_ms", rehydration_time)
metrics.gauge("event_store.events_replayed", num_events)

# Parquet sync
metrics.histogram("analytics.parquet_sync_time_ms", sync_time)
metrics.gauge("analytics.parquet_size_mb", parquet_size_mb)
```

### Logs

```python
# Event saved
logger.info("Event saved", extra={
    "event_id": event.event_id,
    "event_type": event.event_type,
    "write_latency_ms": write_time
})

# Rehydration complete
logger.info("Dashboard rehydrated", extra={
    "events_replayed": num_events,
    "rehydration_time_ms": rehydration_time
})

# Retention cleanup
logger.info("Retention cleanup", extra={
    "events_deleted": num_deleted,
    "cutoff_date": cutoff_date
})
```

---

## Backup & Restore

### Backup Procedure

```bash
# Daily automated backup (cron job)
#!/bin/bash
DATE=$(date +%Y%m%d)
BACKUP_DIR="data/production/backups"

# Stop writes temporarily (optional, but safer)
# systemctl stop marcus-ai

# Backup SQLite database
sqlite3 data/production/events.db ".backup $BACKUP_DIR/events_$DATE.db"

# Backup Parquet files
tar -czf $BACKUP_DIR/analytics_$DATE.tar.gz data/production/analytics/

# Upload to S3 (or GCS)
aws s3 cp $BACKUP_DIR/events_$DATE.db s3://marcus-ai-backups/
aws s3 cp $BACKUP_DIR/analytics_$DATE.tar.gz s3://marcus-ai-backups/

# Restart (if stopped)
# systemctl start marcus-ai

echo "Backup complete: $DATE"
```

### Restore Procedure

```bash
# 1. Download backup from S3
aws s3 cp s3://marcus-ai-backups/events_20251030.db ./events_restore.db

# 2. Stop application
systemctl stop marcus-ai

# 3. Replace database
mv data/production/events.db data/production/events.db.old
mv ./events_restore.db data/production/events.db

# 4. Restart application
systemctl start marcus-ai

# 5. Verify (check event count, latest timestamp)
sqlite3 data/production/events.db "SELECT COUNT(*) FROM events"
```

---

## Future Work

### Phase 2 Enhancements

1. **PostgreSQL Migration**
   - Move to PostgreSQL for better multi-server support
   - SQLite sufficient for Phase 1 (<100 qps), PostgreSQL for Phase 2 (1000+ qps)
   - **Timeline**: December 2025 (Phase 2 production launch)

2. **Real-Time Event Streaming**
   - Kafka or RabbitMQ for event streaming
   - Multiple consumers (analytics, alerting, audit)
   - **Benefit**: Near real-time dashboards

3. **Long-Term Conversation Memory**
   - Store conversation threads (multi-turn)
   - User preferences learned over time
   - **Schema**: conversations table with messages relation

### Phase 3 Enhancements

4. **Time-Series Database**
   - InfluxDB or TimescaleDB for time-series metrics
   - Better than Parquet for high-cardinality queries
   - **Use case**: Per-user latency tracking

5. **Event Replay for Testing**
   - Capture production events → replay in test env
   - Validates refactors don't change behavior
   - **Benefit**: Confidence in deployments

---

## Code Locations

| Component | File Path |
|-----------|-----------|
| **Event Store** | `tools/production_dashboard/infrastructure/sqlite_event_repository.py` |
| **Domain Events** | `tools/production_dashboard/domain/events.py` |
| **Dashboard Service** | `tools/production_dashboard/services/dashboard_service.py` |
| **Parquet Exporter** | `tools/production_dashboard/infrastructure/parquet_exporter.py` |
| **Tests** | `tests/unit/test_memory.py`, `tests/integration/test_event_store.py` |

---

## Global Metadata

**Owner (DRI)**: Engineering Lead  
**Stakeholders**: Product Owner, DevOps, AI/ML Lead  
**Status**: ✅ Active (Phase 1 event sourcing complete, PostgreSQL planned for Phase 2)  
**Last Updated**: October 30, 2025  
**Next Review**: November 30, 2025 (reassess PostgreSQL migration timeline)  
**Related Buckets**: All buckets log events to Memory; Dialogue logs query_executed  
**Related ADRs**: ADR-003 (Storage architecture), ADR-006 (Event sourcing)  

**What Changed (Last 3)**:
- **Oct 30, 2025**: Memory bucket documentation created for Notion framework
- **Oct 22, 2025**: Event sourcing implemented with SQLite WAL, benchmarked at 1200 writes/sec
- **Oct 22, 2025**: Rehydration logic implemented, dashboard restart-safe

---

**Document Version**: 1.0  
**Template**: Notion Framework Bucket Page  
**Related**: See [Architecture Overview] for event sourcing pattern details


