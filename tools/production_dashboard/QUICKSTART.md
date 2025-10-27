# Production Dashboard - Quick Start Guide

Get up and running with the production-ready event-sourced dashboard in 5 minutes.

## 🚀 Installation

### Step 1: Install Dependencies

```bash
# Core dependencies only
pip install streamlit pandas plotly pydantic numpy

# With analytics support (recommended)
pip install streamlit pandas plotly pydantic numpy duckdb

# Full installation (with Marcus AI integration)
pip install -r tools/production_dashboard/requirements.txt
```

### Step 2: Verify Installation

```bash
python -c "import streamlit, pandas, plotly, pydantic; print('✅ Core dependencies OK')"
python -c "import duckdb; print('✅ Analytics support OK')"
```

## 🏃 Running the Dashboard

### Basic Usage

```bash
# Start the dashboard
streamlit run tools/production_dashboard/app.py

# Dashboard will open at: http://localhost:8501
```

On first run, the dashboard will:
1. ✅ Create SQLite database with WAL mode
2. ✅ Initialize event schema and indexes
3. ✅ Set up analytics storage (if DuckDB available)
4. ✅ Launch web interface

### With Custom Configuration

```bash
# Set environment variables for custom config
export APP_DB_PATH="data/production/events.db"
export APP_ANALYTICS_PATH="data/production/analytics"
export APP_REHYDRATION_DAYS="7"
export APP_LOG_LEVEL="info"

# Run with custom config
streamlit run tools/production_dashboard/app.py
```

## 📊 Basic Workflow

### 1. Explore the Dashboard

After starting, you'll see:
- **🏠 Overview**: Key metrics and recent activity
- **🔍 Query Testing**: Execute live queries (requires Marcus AI)
- **📊 Metrics & Analytics**: Aggregated performance metrics
- **🔧 System Health**: Repository and storage status
- **💾 Data Management**: Export, import, backup
- **📈 Event Explorer**: Browse raw event log

### 2. Log Your First Event

Even without Marcus AI, you can programmatically log events:

```python
from tools.production_dashboard import create_dashboard_service

# Create service
service = create_dashboard_service()

# Log a query execution
service.log_query_execution(
    query_text="How should I deal with anger?",
    response_text="Practice restraint and rational thinking.",
    model_used="claude",
    timings={
        "retrieval": 0.15,
        "personality": 0.05,
        "routing": 0.01,
        "prompt": 0.02,
        "generation": 2.5,
        "total": 2.73,
    },
    context_passages=[
        {"id": "passage_1", "text": "...", "rank": 1, "metadata": {}}
    ],
)

print("✅ Event logged to durable storage!")
```

### 3. Verify Restart Safety

Test the stateless design:

```bash
# 1. Log some events (run the code above)

# 2. Note the metrics in the dashboard

# 3. Stop Streamlit (Ctrl+C)

# 4. Restart
streamlit run tools/production_dashboard/app.py

# 5. Verify: Metrics should be identical (rehydrated from events)
```

### 4. Export Data

```python
from tools.production_dashboard import create_dashboard_service
from datetime import datetime, timedelta

service = create_dashboard_service()

# Export last 30 days to JSON
service.export_events(
    output_path="exports/events_backup.json",
    format="json",
    start_date=datetime.utcnow() - timedelta(days=30)
)

print("✅ Events exported!")
```

### 5. Query Metrics

```python
from tools.production_dashboard import create_dashboard_service
from datetime import datetime, timedelta

service = create_dashboard_service()

# Get metrics for last 7 days
metrics = service.compute_metrics(
    start_time=datetime.utcnow() - timedelta(days=7)
)

print(f"Total queries: {metrics['total_queries']}")
print(f"Success rate: {metrics['success_rate']:.1f}%")
print(f"P95 latency: {metrics['p95_latency_ms']:.0f}ms")
print(f"Model usage: {metrics['model_usage']}")
```

## 🎯 Common Tasks

### Task 1: Monitor System Health

```python
service = create_dashboard_service()
health = service.get_health_status()

print(f"Repository: {'✅' if health['repository']['reachable'] else '❌'}")
print(f"Events: {health['repository']['event_count']:,}")
print(f"DB size: {health['repository']['storage_size_bytes'] / 1024 / 1024:.1f} MB")
```

### Task 2: Create Backup

```python
service = create_dashboard_service()
backup_path = service.create_backup("backups/events_backup.db")
print(f"✅ Backup created: {backup_path}")
```

### Task 3: Browse Events

```python
from tools.production_dashboard.domain.events import EventFilter, EventKind
from datetime import datetime, timedelta

service = create_dashboard_service()

# Query last 100 query events
filters = EventFilter(
    kinds=[EventKind.QUERY_EXECUTED, EventKind.QUERY_FAILED],
    start_time=datetime.utcnow() - timedelta(days=7),
    limit=100
)

events = service.repository.query_events(filters)

for event in events[:5]:
    print(f"{event.timestamp}: {event.kind.value}")
    print(f"  Query: {event.payload.get('query_text', 'N/A')[:50]}...")
```

### Task 4: Rehydrate State

```python
service = create_dashboard_service()

# Rebuild state from events
state = service.rehydrate()

print(f"Query history: {len(state['query_history'])} items")
print(f"Total queries: {state['total_queries']}")
print(f"Success rate: {state['successful_queries'] / state['total_queries'] * 100:.1f}%")
print(f"Model usage: {dict(state['model_usage'])}")
```

## 🔧 Configuration

### Environment Variables

```bash
# Database
export APP_DB_PATH="data/production/events.db"
export APP_STORAGE="sqlite"  # Future: postgres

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
```

### Programmatic Configuration

```python
from tools.production_dashboard.config import ApplicationConfig
from tools.production_dashboard import create_dashboard_service

# Create custom config
config = ApplicationConfig(
    version="1.0.0",
    database=DatabaseConfig(
        db_path="custom/path/events.db"
    ),
    rehydration_window_days=14
)

# Create service with custom config
service = create_dashboard_service(config)
```

## 📈 Next Steps

1. **Read the full README**: `tools/production_dashboard/README.md`
2. **Explore the architecture**: Review domain/infrastructure separation
3. **Integrate with your app**: Log events from your application
4. **Set up backups**: Schedule regular backups with cron
5. **Monitor metrics**: Set up alerts on success rate, latency
6. **Scale up**: Consider Postgres for multi-instance deployments

## 🐛 Troubleshooting

### Dashboard won't start

```bash
# Check Python version (need 3.9+)
python --version

# Reinstall dependencies
pip install --upgrade streamlit pandas plotly pydantic numpy

# Check for port conflicts
lsof -i :8501
```

### Events not persisting

```bash
# Check database file
ls -lh data/production/events.db

# Verify WAL mode
sqlite3 data/production/events.db "PRAGMA journal_mode;"
# Should output: wal

# Check write permissions
touch data/production/test && rm data/production/test
```

### Slow performance

```bash
# Reduce rehydration window
export APP_REHYDRATION_DAYS=3

# Check event count
sqlite3 data/production/events.db "SELECT COUNT(*) FROM events;"

# Archive old events if count > 100K
```

## 💡 Tips & Best Practices

1. **Keep rehydration window small**: Default 7 days is good for most use cases
2. **Regular backups**: Schedule daily backups with retention policy
3. **Monitor DB size**: Archive or delete old events periodically
4. **Use tags**: Add tags to events for easier filtering and analysis
5. **Test restart safety**: Periodically verify state survives restarts

## 📚 Resources

- **Full Documentation**: `README.md`
- **Architecture Guide**: `README.md#architecture`
- **API Reference**: See docstrings in code
- **Examples**: `tools/production_dashboard/examples/` (coming soon)

## 🤝 Need Help?

- Check the full README for detailed documentation
- Review code comments and docstrings
- Open an issue on the project repository
- Consult the references in README.md

---

**Happy monitoring! 🎉**


