"""
Configuration Management
========================

Environment-driven configuration for production deployments.

Pattern:
- 12-factor app: Config via environment variables
- Type-safe: Pydantic validation catches misconfigurations early
- Defaults: Sensible local-dev defaults, production overrides
- Secrets: Never commit credentials; load from env or secrets manager

Environment Variables:
- APP_DB_PATH: SQLite database path
- APP_STORAGE: sqlite|postgres (future)
- APP_ANALYTICS_PATH: Parquet/DuckDB analytics directory
- APP_BACKUP_DIR: Backup storage location
- APP_RETENTION_DAYS: Data retention policy (default 90)
- APP_LOG_LEVEL: debug|info|warning|error
- APP_VERSION: Application version string

References:
- https://12factor.net/config
"""

import os
from pathlib import Path
from typing import Optional, Literal
from pydantic import BaseModel, Field, field_validator


class DatabaseConfig(BaseModel):
    """Database configuration"""
    
    storage_type: Literal["sqlite", "postgres"] = Field(
        default="sqlite",
        description="Storage backend type"
    )
    
    db_path: Path = Field(
        default=Path("data/production/events.db"),
        description="SQLite database file path"
    )
    
    enable_wal: bool = Field(
        default=True,
        description="Enable WAL mode for SQLite"
    )
    
    connection_timeout: int = Field(
        default=30,
        ge=1,
        le=300,
        description="Connection timeout in seconds"
    )
    
    @field_validator("db_path", mode="before")
    @classmethod
    def resolve_path(cls, v):
        """Resolve and create parent directories"""
        path = Path(v)
        path.parent.mkdir(parents=True, exist_ok=True)
        return path


class AnalyticsConfig(BaseModel):
    """Analytics storage configuration"""
    
    enabled: bool = Field(
        default=True,
        description="Enable Parquet/DuckDB analytics"
    )
    
    base_path: Path = Field(
        default=Path("data/production/analytics"),
        description="Analytics Parquet storage directory"
    )
    
    retention_days: int = Field(
        default=90,
        ge=1,
        le=3650,
        description="Days to keep hot data before archiving"
    )
    
    auto_export: bool = Field(
        default=True,
        description="Automatically export to Parquet periodically"
    )
    
    export_interval_hours: int = Field(
        default=24,
        ge=1,
        le=168,
        description="Hours between automatic Parquet exports"
    )
    
    @field_validator("base_path", mode="before")
    @classmethod
    def resolve_path(cls, v):
        """Resolve and create directories"""
        path = Path(v)
        path.mkdir(parents=True, exist_ok=True)
        return path


class BackupConfig(BaseModel):
    """Backup configuration"""
    
    enabled: bool = Field(
        default=True,
        description="Enable automatic backups"
    )
    
    backup_dir: Path = Field(
        default=Path("data/production/backups"),
        description="Backup storage directory"
    )
    
    daily_backups: int = Field(
        default=7,
        ge=0,
        le=90,
        description="Number of daily backups to retain"
    )
    
    weekly_backups: int = Field(
        default=4,
        ge=0,
        le=52,
        description="Number of weekly backups to retain"
    )
    
    auto_backup: bool = Field(
        default=True,
        description="Run automatic backups on schedule"
    )
    
    @field_validator("backup_dir", mode="before")
    @classmethod
    def resolve_path(cls, v):
        """Resolve and create backup directory"""
        path = Path(v)
        path.mkdir(parents=True, exist_ok=True)
        return path


class ObservabilityConfig(BaseModel):
    """Logging and observability configuration"""
    
    log_level: Literal["debug", "info", "warning", "error"] = Field(
        default="info",
        description="Logging level"
    )
    
    log_path: Optional[Path] = Field(
        default=Path("logs/dashboard.log"),
        description="Log file path (None for stdout only)"
    )
    
    enable_metrics: bool = Field(
        default=True,
        description="Enable metrics collection"
    )
    
    metrics_interval_seconds: int = Field(
        default=60,
        ge=10,
        le=3600,
        description="Seconds between metrics snapshots"
    )
    
    enable_health_checks: bool = Field(
        default=True,
        description="Enable periodic health checks"
    )
    
    health_check_interval_seconds: int = Field(
        default=300,
        ge=30,
        le=3600,
        description="Seconds between health checks"
    )


class ApplicationConfig(BaseModel):
    """Root application configuration"""
    
    version: str = Field(
        default="1.0.0",
        description="Application version"
    )
    
    environment: Literal["development", "staging", "production"] = Field(
        default="development",
        description="Deployment environment"
    )
    
    database: DatabaseConfig = Field(default_factory=DatabaseConfig)
    analytics: AnalyticsConfig = Field(default_factory=AnalyticsConfig)
    backup: BackupConfig = Field(default_factory=BackupConfig)
    observability: ObservabilityConfig = Field(default_factory=ObservabilityConfig)
    
    # Dashboard-specific
    dashboard_title: str = Field(
        default="Marcus AI - Production Dashboard",
        description="Dashboard page title"
    )
    
    page_icon: str = Field(
        default="🏛️",
        description="Dashboard page icon"
    )
    
    rehydration_window_days: int = Field(
        default=7,
        ge=1,
        le=90,
        description="Days of events to load on startup for UI state"
    )
    
    max_query_history: int = Field(
        default=1000,
        ge=10,
        le=10000,
        description="Maximum query history items to keep in memory"
    )
    
    @classmethod
    def from_environment(cls) -> "ApplicationConfig":
        """Load configuration from environment variables"""
        
        # Database config
        db_config = DatabaseConfig(
            storage_type=os.getenv("APP_STORAGE", "sqlite"),
            db_path=os.getenv("APP_DB_PATH", "data/production/events.db"),
            enable_wal=os.getenv("APP_DB_WAL", "true").lower() == "true",
        )
        
        # Analytics config
        analytics_config = AnalyticsConfig(
            enabled=os.getenv("APP_ANALYTICS_ENABLED", "true").lower() == "true",
            base_path=os.getenv("APP_ANALYTICS_PATH", "data/production/analytics"),
            retention_days=int(os.getenv("APP_RETENTION_DAYS", "90")),
            auto_export=os.getenv("APP_ANALYTICS_AUTO_EXPORT", "true").lower() == "true",
        )
        
        # Backup config
        backup_config = BackupConfig(
            enabled=os.getenv("APP_BACKUP_ENABLED", "true").lower() == "true",
            backup_dir=os.getenv("APP_BACKUP_DIR", "data/production/backups"),
            auto_backup=os.getenv("APP_AUTO_BACKUP", "true").lower() == "true",
        )
        
        # Observability config
        observability_config = ObservabilityConfig(
            log_level=os.getenv("APP_LOG_LEVEL", "info"),
            log_path=os.getenv("APP_LOG_PATH", "logs/dashboard.log"),
            enable_metrics=os.getenv("APP_METRICS_ENABLED", "true").lower() == "true",
        )
        
        return cls(
            version=os.getenv("APP_VERSION", "1.0.0"),
            environment=os.getenv("APP_ENVIRONMENT", "development"),
            database=db_config,
            analytics=analytics_config,
            backup=backup_config,
            observability=observability_config,
            rehydration_window_days=int(os.getenv("APP_REHYDRATION_DAYS", "7")),
        )
    
    def display_config(self) -> str:
        """Generate human-readable config summary"""
        lines = [
            f"🔧 Application Configuration",
            f"{'=' * 60}",
            f"Version: {self.version}",
            f"Environment: {self.environment}",
            "",
            f"📊 Database:",
            f"  Type: {self.database.storage_type}",
            f"  Path: {self.database.db_path}",
            f"  WAL Mode: {self.database.enable_wal}",
            "",
            f"📈 Analytics:",
            f"  Enabled: {self.analytics.enabled}",
            f"  Path: {self.analytics.base_path}",
            f"  Retention: {self.analytics.retention_days} days",
            "",
            f"💾 Backups:",
            f"  Enabled: {self.backup.enabled}",
            f"  Directory: {self.backup.backup_dir}",
            f"  Daily retention: {self.backup.daily_backups}",
            "",
            f"📝 Observability:",
            f"  Log level: {self.observability.log_level}",
            f"  Metrics: {self.observability.enable_metrics}",
            f"  Health checks: {self.observability.enable_health_checks}",
        ]
        
        return "\n".join(lines)


# Global singleton configuration
_config: Optional[ApplicationConfig] = None


def get_config() -> ApplicationConfig:
    """Get global configuration singleton"""
    global _config
    
    if _config is None:
        _config = ApplicationConfig.from_environment()
    
    return _config


def reset_config() -> None:
    """Reset configuration (useful for testing)"""
    global _config
    _config = None


