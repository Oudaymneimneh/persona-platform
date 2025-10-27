# Production-Ready Event-Sourced Dashboard

[![Python 3.9+](https://img.shields.io/badge/python-3.9+-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)

A **stateless, restart-safe Streamlit dashboard** backed by durable event storage, designed for production deployments.

## 🎯 Key Features

### ✅ Stateless & Restart-Safe
- **No data loss on restart**: All state is derived from durable event logs
- **Process can crash and recover**: Rehydration rebuilds UI state from events
- **Horizontal scalability**: Multiple instances can share the same event store

### 📊 Event Sourcing Architecture
- **Append-only event log**: All mutations stored as immutable events
- **Audit trail built-in**: Full history of every action and result
- **Time travel**: Replay events to any point in time
- **Schema evolution**: Version events for backward compatibility

### 🚀 Production-Grade Reliability
- **SQLite WAL mode**: Concurrent reads + single writer, crash-safe
- **Automatic backups**: Scheduled backups with retention policy
- **Health checks**: Built-in observability and diagnostics
- **Export/Import**: Migrate data between environments

### 📈 Analytics-Friendly
- **DuckDB + Parquet**: Fast columnar analytics on historical data
- **Partitioned storage**: Query by date for efficiency
- **Aggregation queries**: P50/P95/P99 latency, success rates, error taxonomy
- **Retention policies**: Archive old data automatically

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                     Streamlit UI (Stateless)                │
│  - Query Testing  - Metrics  - Health  - Data Management    │
└────────────────────────┬────────────────────────────────────┘
                         │
                         ▼
┌─────────────────────────────────────────────────────────────┐
│                    Dashboard Service                         │
│  - Rehydration   - Event Logging   - Metrics Computation    │
└────────────┬──────────────────────────┬─────────────────────┘
             │                          │
             ▼                          ▼
┌──────────────────────┐   ┌───────────────────────────────┐
│   Event Repository   │   │     Analytics Store           │
│   (SQLite WAL)       │   │   (DuckDB + Parquet)          │
│                      │   │                               │
│ - Append-only log    │   │ - Columnar storage            │
│ - ACID transactions  │   │ - Fast aggregations           │
│ - Idempotent writes  │   │ - Date-partitioned            │
└──────────────────────┘   └───────────────────────────────┘
```

### Separation of Concerns

1. **Domain Layer**: Events, models, repository interface
   - `domain/events.py` - Pydantic event models
   - `domain/repository.py` - Abstract repository interface

2. **Infrastructure Layer**: Concrete storage implementations
   - `infrastructure/sqlite_repository.py` - SQLite with WAL mode
   - `infrastructure/analytics_store.py` - DuckDB/Parquet analytics

3. **Service Layer**: Business logic and orchestration
   - `services/dashboard_service.py` - Rehydration, metrics, logging

4. **UI Layer**: Stateless Streamlit views
   - `app.py` - Dashboard UI (zero persistent state)

## 🚀 Quick Start

### Prerequisites

```bash
Python 3.9+
pip install streamlit pandas plotly pydantic numpy duckdb
```

### Installation

```bash
# Install dependencies
pip install -r requirements.txt

# Or install production dashboard dependencies specifically
pip install streamlit pandas plotly pydantic numpy duckdb
```

### Run the Dashboard

```bash
streamlit run tools/production_dashboard/app.py
```

The dashboard will:
1. Initialize SQLite database (WAL mode enabled)
2. Rehydrate state from last 7 days of events
3. Launch at `http://localhost:8501`

### Configuration via Environment

```bash
# Database
export APP_DB_PATH="data/production/events.db"
export APP_STORAGE="sqlite"  # postgres support coming soon

# Analytics
export APP_ANALYTICS_PATH="data/production/analytics"
export APP_ANALYTICS_ENABLED="true"
export APP_RETENTION_DAYS="90"

# Backups
export APP_BACKUP_DIR="data/production/backups"
export APP_BACKUP_ENABLED="true"

# Observability
export APP_LOG_LEVEL="info"  # debug|info|warning|error
export APP_METRICS_ENABLED="true"

# Rehydration
export APP_REHYDRATION_DAYS="7"

# Run with custom config
streamlit run tools/production_dashboard/app.py
```

## 📋 Usage Guide

### 1. Query Testing

Execute live queries and watch the event flow:

```python
from tools.production_dashboard import create_dashboard_service

service = create_dashboard_service()

# Log a query execution
service.log_query_execution(
    query_text="How should I deal with anger?",
    response_text="Marcus would say...",
    model_used="claude",
    timings={
        "retrieval": 0.15,
        "personality": 0.05,
        "routing": 0.01,
        "prompt": 0.02,
        "generation": 2.5,
        "total": 2.73,
    },
    context_passages=[...],
)

# State is automatically persisted to event store
```

### 2. Rehydration (Restart Recovery)

```python
from tools.production_dashboard import create_dashboard_service

service = create_dashboard_service()

# Rebuild state from events (last N days)
state = service.rehydrate()

# State contains:
# - query_history: List of all queries
# - total_queries, successful_queries, failed_queries
# - model_usage: Counter of model usage
# - error_types: Counter of error types
# - latencies: List of response times

print(f"Rehydrated {len(state['query_history'])} queries")
print(f"Success rate: {state['successful_queries'] / state['total_queries'] * 100:.1f}%")
```

### 3. Metrics & Analytics

```python
from datetime import datetime, timedelta

service = create_dashboard_service()

# Compute metrics for last 30 days
start_time = datetime.utcnow() - timedelta(days=30)
metrics = service.compute_metrics(start_time=start_time)

print(f"Total queries: {metrics['total_queries']}")
print(f"Success rate: {metrics['success_rate']:.1f}%")
print(f"P95 latency: {metrics['p95_latency_ms']:.0f}ms")
print(f"Model usage: {metrics['model_usage']}")
```

### 4. Export/Import/Backup

```python
service = create_dashboard_service()

# Export to JSON
count = service.export_events("backups/events_backup.json", format="json")
print(f"Exported {count} events")

# Import from JSON (idempotent)
count = service.import_events("backups/events_backup.json", format="json")
print(f"Imported {count} new events")

# Create database backup
backup_path = service.create_backup("backups/events_20250122.db")
print(f"Backup created: {backup_path}")
```

### 5. Health Checks

```python
service = create_dashboard_service()

health = service.get_health_status()

print(f"Repository: {'✅' if health['repository']['reachable'] else '❌'}")
print(f"Event count: {health['repository']['event_count']}")
print(f"DB size: {health['repository']['storage_size_bytes'] / 1024 / 1024:.1f} MB")

if 'analytics' in health:
    print(f"Analytics files: {health['analytics']['active_files']}")
```

## 🧪 Testing

### Kill-and-Restore Test

This is the key test for restart safety:

```bash
# 1. Start dashboard
streamlit run tools/production_dashboard/app.py

# 2. Execute some queries, note the state

# 3. Kill the process (Ctrl+C)

# 4. Restart
streamlit run tools/production_dashboard/app.py

# 5. Verify: State should be identical (rehydrated from events)
```

### Chaos Mini-Drill

Test resilience to write failures:

```python
import os
import time

service = create_dashboard_service()

# Simulate write failure by making DB read-only
db_path = service.repository.db_path
os.chmod(db_path, 0o444)

# Try to log event (should queue or fail gracefully)
try:
    service.log_query_execution(...)
except Exception as e:
    print(f"Expected failure: {e}")

# Restore permissions
os.chmod(db_path, 0o644)

# Events should be persisted when DB becomes writable
```

## 📊 Dashboard Pages

### 🏠 Overview
- Key metrics: total queries, success rate, latency
- Model usage distribution
- Recent activity feed
- Rehydration status

### 🔍 Query Testing
- Live query execution
- Pipeline visualization (retrieval → routing → generation)
- Performance breakdown
- Event logging in real-time

### 📊 Metrics & Analytics
- Time-series metrics
- Latency percentiles (P50, P95, P99)
- Model usage distribution
- Error taxonomy

### 🔧 System Health
- Repository health check
- Analytics store status
- Configuration viewer
- Restart safety verification

### 💾 Data Management
- Export events to JSON/Parquet
- Import events (idempotent)
- Create database backups
- Retention policy management

### 📈 Event Explorer
- Browse raw event log
- Filter by type, date range, actor
- Inspect event payloads
- Audit trail investigation

## 🔧 Configuration

### ApplicationConfig

All configuration is managed via `config.py` with environment variable overrides:

```python
from tools.production_dashboard import get_config

config = get_config()

# Database
config.database.db_path          # SQLite file path
config.database.enable_wal       # Enable WAL mode (default: true)
config.database.storage_type     # "sqlite" or "postgres"

# Analytics
config.analytics.enabled         # Enable Parquet analytics
config.analytics.base_path       # Analytics storage directory
config.analytics.retention_days  # Days to keep hot data

# Backups
config.backup.enabled            # Enable automatic backups
config.backup.backup_dir         # Backup storage directory
config.backup.daily_backups      # Number of daily backups to retain

# Observability
config.observability.log_level   # "debug" | "info" | "warning" | "error"
config.observability.enable_metrics      # Enable metrics collection
config.observability.enable_health_checks # Enable health checks

# Dashboard
config.rehydration_window_days   # Days to rehydrate on startup
config.max_query_history         # Max queries to keep in memory
```

## 🎨 Design Patterns

### 1. Event Sourcing
**Problem**: State loss on restart, no audit trail, hard to debug.

**Solution**: Store all state changes as immutable events. Current state = replay(events).

```python
# Instead of mutating state...
state.query_count += 1  # ❌ Lost on restart

# ...we log events
event = DomainEvent.query_executed(...)
repository.save_event(event)  # ✅ Durable, auditable
```

### 2. Repository Pattern
**Problem**: UI coupled to specific database (hard to test, hard to swap).

**Solution**: Abstract data access behind interface. Domain depends on interface, not implementation.

```python
# Domain depends on interface
class EventRepository(ABC):
    @abstractmethod
    def save_event(self, event: DomainEvent) -> bool:
        pass

# Infrastructure provides implementation
class SQLiteEventRepository(EventRepository):
    def save_event(self, event: DomainEvent) -> bool:
        # SQLite-specific code
        ...
```

### 3. Rehydration (CQRS Read Model)
**Problem**: UI state is lost on restart.

**Solution**: Rebuild state by replaying events. State is derived, not stored.

```python
def rehydrate() -> DashboardState:
    events = repository.get_events_since(last_7_days)
    
    state = DashboardState()
    for event in events:
        apply_event_to_state(event, state)  # Replay
    
    return state
```

### 4. Write-Ahead Logging (WAL)
**Problem**: SQLite readers block writers (poor concurrency).

**Solution**: Enable WAL mode. Writes append to WAL, readers read from main DB.

```python
conn.execute("PRAGMA journal_mode=WAL")  # Concurrent reads + writes
conn.execute("PRAGMA synchronous=FULL")  # Crash-safe
```

## 📈 Scaling & Performance

### Current Scale
- **Throughput**: ~100 events/second (single writer)
- **Storage**: ~1 KB per event (compressed)
- **Query latency**: <10ms for recent events
- **Rehydration**: ~1000 events/second

### Vertical Scaling (Single Instance)
1. **Increase WAL size**: `PRAGMA wal_autocheckpoint=10000`
2. **Larger cache**: `PRAGMA cache_size=-100000` (100 MB)
3. **Batch writes**: `save_events_batch()` for bulk inserts

### Horizontal Scaling (Multi-Instance)
1. **Shared SQLite**: Mount on network filesystem (NFS, EFS)
2. **Postgres migration**: Swap repository to `PostgresEventRepository`
3. **Read replicas**: Separate read-only dashboards from writer

### Analytics Scaling
- **Parquet partitioning**: Filter by date without full scans
- **DuckDB parallelism**: Automatically uses all CPU cores
- **Pre-aggregation**: Materialize metrics snapshots periodically

## 🔒 Security & Compliance

### Data Classification
- **PII fields**: `query_text`, `response_text` may contain sensitive data
- **Non-PII**: `trace_id`, `timestamp`, `model_used`, `latency`

### Mitigation Strategies
1. **Hash sensitive fields**: `query_text_hash = sha256(query_text)`
2. **Retention policies**: Delete events after N days
3. **Access control**: Restrict dashboard access (OAuth, RBAC)
4. **Encryption at rest**: Encrypt SQLite file with LUKS/dm-crypt

### Audit Trail
- All events are timestamped and immutable
- `actor` field tracks who triggered event
- `trace_id` enables full request tracing

## 🐛 Troubleshooting

### Dashboard won't start
```bash
# Check dependencies
pip install streamlit pandas plotly pydantic numpy duckdb

# Check database path
ls -lh data/production/events.db

# Check permissions
chmod 644 data/production/events.db

# Check logs
tail -f logs/dashboard.log
```

### Events not persisting
```bash
# Verify WAL mode
sqlite3 data/production/events.db "PRAGMA journal_mode;"
# Should output: wal

# Check disk space
df -h

# Check write permissions
touch data/production/test_write && rm data/production/test_write
```

### Slow rehydration
```bash
# Reduce rehydration window
export APP_REHYDRATION_DAYS=3

# Check event count
sqlite3 data/production/events.db "SELECT COUNT(*) FROM events;"

# Archive old events
# (Run analytics export, then delete old rows)
```

### Analytics queries failing
```bash
# Check DuckDB installation
python -c "import duckdb; print(duckdb.__version__)"

# Check Parquet files
ls -lh data/production/analytics/

# Disable analytics temporarily
export APP_ANALYTICS_ENABLED=false
```

## 📚 References

### Event Sourcing
- [Martin Fowler - Event Sourcing](https://martinfowler.com/eaaDev/EventSourcing.html)
- [Microsoft - Event Sourcing Pattern](https://learn.microsoft.com/en-us/azure/architecture/patterns/event-sourcing)

### SQLite WAL Mode
- [SQLite WAL Documentation](https://sqlite.org/wal.html)
- [SQLite Performance Tuning](https://www.sqlite.org/pragma.html)

### DuckDB & Analytics
- [DuckDB Parquet](https://duckdb.org/docs/data/parquet)
- [DuckDB Performance Guide](https://duckdb.org/docs/guides/performance/file_formats)

### Repository Pattern
- [Martin Fowler - Repository Pattern](https://martinfowler.com/eaaCatalog/repository.html)
- [Microsoft - Repository Pattern](https://learn.microsoft.com/en-us/dotnet/architecture/microservices/microservice-ddd-cqrs-patterns/infrastructure-persistence-layer-design)

## 🤝 Contributing

Contributions welcome! Areas for improvement:

1. **Postgres support**: Implement `PostgresEventRepository`
2. **Real-time streaming**: WebSocket updates for live dashboards
3. **Advanced analytics**: Anomaly detection, trend forecasting
4. **Multi-tenancy**: Separate event stores per tenant
5. **Kubernetes deployment**: Helm charts, StatefulSets

## 📄 License

MIT License - see [LICENSE](LICENSE) file for details.

## 🙏 Acknowledgments

Built with:
- [Streamlit](https://streamlit.io/) - Dashboard framework
- [SQLite](https://sqlite.org/) - Event storage
- [DuckDB](https://duckdb.org/) - Analytics engine
- [Pydantic](https://pydantic.dev/) - Data validation
- [Plotly](https://plotly.com/) - Visualizations

Inspired by:
- Event Sourcing (Greg Young, Martin Fowler)
- CQRS (Command Query Responsibility Segregation)
- 12-Factor App methodology


