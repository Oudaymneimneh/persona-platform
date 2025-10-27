"""
DuckDB/Parquet Analytics Store
================================

High-performance analytics layer for event data.

Architecture:
- SQLite (primary): Transactional event store, optimized for writes
- DuckDB (analytics): Read-optimized columnar store for aggregations

Parquet Benefits:
- Columnar storage: Only read columns you need (projection pushdown)
- Compression: 10x smaller than JSON
- Partitioning: Filter by date without scanning everything
- Schema evolution: Add columns without breaking old files

DuckDB Benefits:
- Native Parquet reader with pushdown optimization
- SQL interface for complex analytics
- Fast aggregations (GROUP BY, window functions)
- Zero-copy from Parquet to query engine

Pattern:
1. Write events to SQLite (OLTP, append-only)
2. Periodically export to Parquet (OLAP, partitioned by date)
3. Query DuckDB for analytics (fast scans, aggregations)
4. Keep SQLite as source of truth

References:
- https://duckdb.org/docs/data/parquet
- https://duckdb.org/docs/guides/performance/file_formats
"""

import json
from datetime import datetime, timedelta
from pathlib import Path
from typing import List, Dict, Any, Optional
import shutil

try:
    import duckdb
    DUCKDB_AVAILABLE = True
except ImportError:
    DUCKDB_AVAILABLE = False

from ..domain.events import DomainEvent, EventFilter, EventKind


class AnalyticsStore:
    """
    High-performance analytics layer using DuckDB + Parquet.
    
    Data Flow:
    1. Events written to SQLite (fast, transactional)
    2. Periodic export to Parquet files (compressed, partitioned)
    3. DuckDB reads Parquet for analytics (fast aggregations)
    
    Partitioning Strategy:
    - Partition by year/month/day for time-based filtering
    - Keep recent 90 days hot, archive older data
    - Support incremental exports (only new events)
    """
    
    def __init__(self, base_path: str, retention_days: int = 90):
        """
        Initialize analytics store.
        
        Args:
            base_path: Root directory for Parquet files
            retention_days: Days to keep hot data (older data archived)
        """
        self.base_path = Path(base_path)
        self.base_path.mkdir(parents=True, exist_ok=True)
        
        self.retention_days = retention_days
        self.archive_path = self.base_path / "archive"
        self.archive_path.mkdir(exist_ok=True)
        
        if not DUCKDB_AVAILABLE:
            raise ImportError("DuckDB not installed. Run: pip install duckdb")
    
    def export_events_to_parquet(
        self,
        events: List[DomainEvent],
        partition_by_date: bool = True
    ) -> int:
        """
        Export events to Parquet with optional date partitioning.
        
        File structure (partitioned):
            base_path/
              year=2025/
                month=01/
                  day=15/
                    events.parquet
        
        File structure (flat):
            base_path/
              events_2025-01-15.parquet
        
        Returns:
            Number of events exported
        """
        if not events:
            return 0
        
        if partition_by_date:
            # Group events by date
            events_by_date: Dict[str, List[DomainEvent]] = {}
            
            for event in events:
                date_key = event.timestamp.strftime("%Y-%m-%d")
                if date_key not in events_by_date:
                    events_by_date[date_key] = []
                events_by_date[date_key].append(event)
            
            # Write each partition
            total_exported = 0
            for date_key, date_events in events_by_date.items():
                dt = datetime.strptime(date_key, "%Y-%m-%d")
                partition_path = self._get_partition_path(dt)
                
                count = self._write_parquet_file(date_events, partition_path)
                total_exported += count
            
            return total_exported
        else:
            # Write all events to single file
            file_path = self.base_path / f"events_{datetime.utcnow().strftime('%Y%m%d_%H%M%S')}.parquet"
            return self._write_parquet_file(events, file_path)
    
    def _get_partition_path(self, dt: datetime) -> Path:
        """Get Parquet file path for a given date"""
        year = dt.year
        month = dt.month
        day = dt.day
        
        partition_dir = self.base_path / f"year={year}" / f"month={month:02d}" / f"day={day:02d}"
        partition_dir.mkdir(parents=True, exist_ok=True)
        
        return partition_dir / "events.parquet"
    
    def _write_parquet_file(self, events: List[DomainEvent], file_path: Path) -> int:
        """Write events to Parquet file using DuckDB"""
        # Convert events to flat dict structure
        rows = []
        for event in events:
            row = {
                "trace_id": str(event.trace_id),
                "timestamp": event.timestamp.isoformat(),
                "actor": event.actor,
                "kind": event.kind.value,
                "payload_version": event.payload_version,
                "correlation_id": str(event.correlation_id) if event.correlation_id else None,
                "causation_id": str(event.causation_id) if event.causation_id else None,
                # Flatten common payload fields for analytics
                "payload_json": json.dumps(event.payload),
                "tags_json": json.dumps(event.tags),
            }
            
            # Extract common fields from payload for easier querying
            if event.kind == EventKind.QUERY_EXECUTED:
                row.update({
                    "query_text": event.payload.get("query_text"),
                    "model_used": event.payload.get("model_used"),
                    "total_time_ms": event.payload.get("total_time_ms"),
                    "success": True,
                })
            elif event.kind == EventKind.QUERY_FAILED:
                row.update({
                    "query_text": event.payload.get("query_text"),
                    "error_type": event.payload.get("error_type"),
                    "error_message": event.payload.get("error_message"),
                    "success": False,
                })
            
            rows.append(row)
        
        # Write using DuckDB
        file_path.parent.mkdir(parents=True, exist_ok=True)
        
        conn = duckdb.connect(":memory:")
        conn.execute(
            f"""
            COPY (SELECT * FROM {conn.from_df(self._rows_to_df(rows))})
            TO '{file_path}'
            (FORMAT PARQUET, COMPRESSION ZSTD)
            """
        )
        conn.close()
        
        return len(rows)
    
    def _rows_to_df(self, rows: List[Dict[str, Any]]) -> Any:
        """Convert rows to DataFrame-like structure"""
        try:
            import pandas as pd
            return pd.DataFrame(rows)
        except ImportError:
            # Fallback: DuckDB can also work with dict of lists
            if not rows:
                return {}
            
            columns = {}
            for key in rows[0].keys():
                columns[key] = [row.get(key) for row in rows]
            
            return columns
    
    def query_metrics(
        self,
        start_date: Optional[datetime] = None,
        end_date: Optional[datetime] = None
    ) -> Dict[str, Any]:
        """
        Run analytics queries on Parquet data.
        
        Returns aggregated metrics:
        - Total queries
        - Success rate
        - Latency percentiles (p50, p95, p99)
        - Model usage distribution
        - Error taxonomy
        """
        conn = duckdb.connect(":memory:")
        
        # Build file pattern for partitions
        if start_date and end_date:
            # Scan specific date range
            files = self._get_partition_files(start_date, end_date)
        else:
            # Scan all partitions
            files = list(self.base_path.rglob("*.parquet"))
        
        if not files:
            return self._empty_metrics()
        
        # Load all relevant Parquet files
        file_paths = "', '".join(str(f) for f in files)
        
        try:
            # Query success metrics
            success_metrics = conn.execute(f"""
                SELECT
                    COUNT(*) as total_queries,
                    SUM(CASE WHEN kind = 'query_executed' THEN 1 ELSE 0 END) as successful_queries,
                    SUM(CASE WHEN kind = 'query_failed' THEN 1 ELSE 0 END) as failed_queries,
                    AVG(total_time_ms) as mean_latency_ms,
                    PERCENTILE_CONT(0.5) WITHIN GROUP (ORDER BY total_time_ms) as p50_latency_ms,
                    PERCENTILE_CONT(0.95) WITHIN GROUP (ORDER BY total_time_ms) as p95_latency_ms,
                    PERCENTILE_CONT(0.99) WITHIN GROUP (ORDER BY total_time_ms) as p99_latency_ms
                FROM read_parquet(['{file_paths}'])
                WHERE kind IN ('query_executed', 'query_failed')
            """).fetchone()
            
            # Model usage distribution
            model_usage = conn.execute(f"""
                SELECT
                    model_used,
                    COUNT(*) as count
                FROM read_parquet(['{file_paths}'])
                WHERE kind = 'query_executed' AND model_used IS NOT NULL
                GROUP BY model_used
                ORDER BY count DESC
            """).fetchall()
            
            # Error taxonomy
            error_types = conn.execute(f"""
                SELECT
                    error_type,
                    COUNT(*) as count
                FROM read_parquet(['{file_paths}'])
                WHERE kind = 'query_failed' AND error_type IS NOT NULL
                GROUP BY error_type
                ORDER BY count DESC
                LIMIT 10
            """).fetchall()
            
            return {
                "total_queries": success_metrics[0] or 0,
                "successful_queries": success_metrics[1] or 0,
                "failed_queries": success_metrics[2] or 0,
                "success_rate": (success_metrics[1] / success_metrics[0] * 100) if success_metrics[0] > 0 else 0,
                "mean_latency_ms": success_metrics[3],
                "p50_latency_ms": success_metrics[4],
                "p95_latency_ms": success_metrics[5],
                "p99_latency_ms": success_metrics[6],
                "model_usage": {row[0]: row[1] for row in model_usage},
                "error_types": {row[0]: row[1] for row in error_types},
            }
            
        finally:
            conn.close()
    
    def _get_partition_files(self, start_date: datetime, end_date: datetime) -> List[Path]:
        """Get Parquet files for date range"""
        files = []
        current = start_date.replace(hour=0, minute=0, second=0, microsecond=0)
        
        while current <= end_date:
            partition_path = self._get_partition_path(current)
            if partition_path.exists():
                files.append(partition_path)
            current += timedelta(days=1)
        
        return files
    
    def _empty_metrics(self) -> Dict[str, Any]:
        """Return empty metrics structure"""
        return {
            "total_queries": 0,
            "successful_queries": 0,
            "failed_queries": 0,
            "success_rate": 0.0,
            "mean_latency_ms": None,
            "p50_latency_ms": None,
            "p95_latency_ms": None,
            "p99_latency_ms": None,
            "model_usage": {},
            "error_types": {},
        }
    
    def archive_old_data(self) -> int:
        """
        Archive data older than retention_days.
        
        Returns:
            Number of files archived
        """
        cutoff = datetime.utcnow() - timedelta(days=self.retention_days)
        archived_count = 0
        
        for partition_file in self.base_path.rglob("*.parquet"):
            # Extract date from partition path
            try:
                parts = partition_file.parts
                year = int(parts[-4].split('=')[1])
                month = int(parts[-3].split('=')[1])
                day = int(parts[-2].split('=')[1])
                
                file_date = datetime(year, month, day)
                
                if file_date < cutoff:
                    # Move to archive
                    relative_path = partition_file.relative_to(self.base_path)
                    archive_dest = self.archive_path / relative_path
                    archive_dest.parent.mkdir(parents=True, exist_ok=True)
                    
                    shutil.move(str(partition_file), str(archive_dest))
                    archived_count += 1
                    
            except (ValueError, IndexError):
                # Skip files with unexpected structure
                continue
        
        return archived_count
    
    def get_storage_stats(self) -> Dict[str, Any]:
        """Get storage statistics"""
        active_files = list(self.base_path.rglob("*.parquet"))
        active_size = sum(f.stat().st_size for f in active_files if f.is_file())
        
        archive_files = list(self.archive_path.rglob("*.parquet"))
        archive_size = sum(f.stat().st_size for f in archive_files if f.is_file())
        
        return {
            "active_files": len(active_files),
            "active_size_bytes": active_size,
            "active_size_mb": active_size / 1024 / 1024,
            "archive_files": len(archive_files),
            "archive_size_bytes": archive_size,
            "archive_size_mb": archive_size / 1024 / 1024,
            "total_size_mb": (active_size + archive_size) / 1024 / 1024,
        }


