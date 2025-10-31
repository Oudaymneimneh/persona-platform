# PostgreSQL Setup Guide for Marcus AI

**Quick Start for Local Development & Production**

---

## 🚀 Quick Start (5 minutes)

### Option 1: Docker (Recommended - No installation needed)

```bash
# Create docker-compose.yml in project root
cat > docker-compose.yml << 'EOF'
version: '3.8'

services:
  postgres:
    image: postgres:15-alpine
    environment:
      POSTGRES_USER: marcus
      POSTGRES_PASSWORD: marcus_dev_password
      POSTGRES_DB: marcus_ai
    ports:
      - "5432:5432"
    volumes:
      - postgres_data:/var/lib/postgresql/data
      - ./scripts/init_db.sql:/docker-entrypoint-initdb.d/init.sql
    healthcheck:
      test: ["CMD-SHELL", "pg_isready -U marcus"]
      interval: 10s
      timeout: 5s
      retries: 5

  pgadmin:
    image: dpage/pgadmin4:latest
    environment:
      PGADMIN_DEFAULT_EMAIL: admin@example.com
      PGADMIN_DEFAULT_PASSWORD: admin
    ports:
      - "5050:80"
    depends_on:
      - postgres

volumes:
  postgres_data:
EOF

# Start PostgreSQL
docker-compose up -d

# Verify it's running
docker-compose ps
```

### Option 2: Native PostgreSQL (macOS with Homebrew)

```bash
# Install PostgreSQL
brew install postgresql@15

# Start service
brew services start postgresql@15

# Create database
createdb -U postgres marcus_ai

# Verify
psql -U postgres marcus_ai -c "SELECT version();"
```

### Option 3: Native PostgreSQL (Linux Ubuntu/Debian)

```bash
# Install
sudo apt update
sudo apt install postgresql postgresql-contrib

# Start service
sudo systemctl start postgresql

# Create database
sudo -u postgres createdb marcus_ai

# Verify
sudo -u postgres psql marcus_ai -c "SELECT version();"
```

---

## 🔧 Environment Setup

### 1. Create `.env` file

```bash
cat > .env << 'EOF'
# Database Configuration
DATABASE_URL=postgresql://marcus:marcus_dev_password@localhost:5432/marcus_ai

# Environment
ENVIRONMENT=development
DEBUG=true

# Astra DB (can be removed if migrating)
# ASTRA_DB_TOKEN=
# ASTRA_DB_API_ENDPOINT=

# AI Services
OPENAI_API_KEY=your_key_here
ANTHROPIC_API_KEY=your_key_here

# Feature Flags
ENABLE_ANALYTICS=true
ENABLE_PERSONALIZATION=true
EOF
```

### 2. Install Python Dependencies

```bash
# Update requirements.txt with PostgreSQL driver
pip install psycopg2-binary sqlalchemy alembic

# Or add to requirements.txt:
# psycopg2-binary>=2.9.0
# sqlalchemy>=2.0.0
# alembic>=1.12.0
```

### 3. Create Database Connection Module

Create `src/database/postgres_client.py`:

```python
"""
PostgreSQL database client for Marcus AI
"""

import os
from typing import Optional, Dict, Any
from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker, Session
from sqlalchemy.exc import SQLAlchemyError
import logging

logger = logging.getLogger(__name__)

DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "postgresql://marcus:marcus_dev_password@localhost:5432/marcus_ai"
)

# Create engine with connection pooling
engine = create_engine(
    DATABASE_URL,
    pool_size=10,
    max_overflow=20,
    pool_pre_ping=True,  # Verify connections before using
    echo=False  # Set to True to see SQL queries
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def get_db() -> Session:
    """Get database session for dependency injection"""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def init_db():
    """Initialize database tables"""
    from .models import Base  # Import your SQLAlchemy models
    Base.metadata.create_all(bind=engine)
    logger.info("Database initialized")


def health_check() -> bool:
    """Check if database is healthy"""
    try:
        with engine.connect() as conn:
            conn.execute(text("SELECT 1"))
        logger.info("Database health check passed")
        return True
    except SQLAlchemyError as e:
        logger.error(f"Database health check failed: {e}")
        return False


def execute_query(query: str) -> Any:
    """Execute raw SQL query"""
    try:
        with engine.connect() as conn:
            result = conn.execute(text(query))
            return result.fetchall()
    except SQLAlchemyError as e:
        logger.error(f"Query execution failed: {e}")
        return None
```

---

## 📊 Create Schema

### Option 1: Using SQL File (Recommended)

Create `scripts/init_db.sql`:

```sql
-- Enable UUID extension
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";

-- Enable pg_trgm for full-text search
CREATE EXTENSION IF NOT EXISTS pg_trgm;

-- Users table
CREATE TABLE IF NOT EXISTS users (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    username VARCHAR(255) UNIQUE NOT NULL,
    email VARCHAR(255) UNIQUE NOT NULL,
    password_hash VARCHAR(255),
    is_active BOOLEAN DEFAULT true,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Profiles table
CREATE TABLE IF NOT EXISTS profiles (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id UUID NOT NULL UNIQUE REFERENCES users(id) ON DELETE CASCADE,
    name VARCHAR(255),
    life_stage VARCHAR(255),
    life_situation TEXT,
    primary_focus JSONB,
    virtues_to_develop JSONB,
    life_challenges JSONB,
    philosophy_practice JSONB,
    wisdom_preference VARCHAR(255),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Reflections table
CREATE TABLE IF NOT EXISTS reflections (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    text TEXT NOT NULL,
    category VARCHAR(255),
    embedding FLOAT8[],  -- For pgvector: VECTOR(384)
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Notes table
CREATE TABLE IF NOT EXISTS notes (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    text TEXT NOT NULL,
    note_type VARCHAR(50),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- User interactions (analytics)
CREATE TABLE IF NOT EXISTS user_interactions (
    id BIGSERIAL PRIMARY KEY,
    user_id UUID REFERENCES users(id) ON DELETE SET NULL,
    query TEXT,
    query_length INTEGER,
    passage_id VARCHAR(255),
    selected BOOLEAN,
    feedback_score REAL,
    time_of_day VARCHAR(10),
    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Conversations
CREATE TABLE IF NOT EXISTS conversations (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    title VARCHAR(255),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Conversation messages
CREATE TABLE IF NOT EXISTS conversation_messages (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    conversation_id UUID NOT NULL REFERENCES conversations(id) ON DELETE CASCADE,
    role VARCHAR(20),
    content TEXT NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Stoic passages (knowledge base)
CREATE TABLE IF NOT EXISTS stoic_passages (
    id VARCHAR(255) PRIMARY KEY,
    content TEXT NOT NULL,
    source VARCHAR(255),
    author VARCHAR(255),
    themes JSONB,
    embedding FLOAT8[],  -- For pgvector: VECTOR(384)
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- RAG retrievals
CREATE TABLE IF NOT EXISTS rag_retrievals (
    id BIGSERIAL PRIMARY KEY,
    user_id UUID REFERENCES users(id) ON DELETE SET NULL,
    query TEXT,
    top_score REAL,
    passages_returned INTEGER,
    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Analytics metrics
CREATE TABLE IF NOT EXISTS analytics_metrics (
    id BIGSERIAL PRIMARY KEY,
    metric_name VARCHAR(255) NOT NULL,
    metric_value REAL,
    metadata JSONB,
    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Create indexes for performance
CREATE INDEX IF NOT EXISTS idx_profiles_user_id ON profiles(user_id);
CREATE INDEX IF NOT EXISTS idx_reflections_user_created ON reflections(user_id, created_at DESC);
CREATE INDEX IF NOT EXISTS idx_notes_user_created ON notes(user_id, created_at DESC);
CREATE INDEX IF NOT EXISTS idx_interactions_user_timestamp ON user_interactions(user_id, timestamp DESC);
CREATE INDEX IF NOT EXISTS idx_interactions_passage ON user_interactions(passage_id);
CREATE INDEX IF NOT EXISTS idx_conversations_user_created ON conversations(user_id, created_at DESC);
CREATE INDEX IF NOT EXISTS idx_messages_conversation ON conversation_messages(conversation_id);
CREATE INDEX IF NOT EXISTS idx_rag_user_timestamp ON rag_retrievals(user_id, timestamp DESC);
CREATE INDEX IF NOT EXISTS idx_metrics_timestamp ON analytics_metrics(metric_name, timestamp DESC);

-- Grants (if using separate application user)
-- GRANT CONNECT ON DATABASE marcus_ai TO marcus;
-- GRANT USAGE ON SCHEMA public TO marcus;
-- GRANT ALL PRIVILEGES ON ALL TABLES IN SCHEMA public TO marcus;
-- GRANT ALL PRIVILEGES ON ALL SEQUENCES IN SCHEMA public TO marcus;
```

Apply schema:

```bash
# If using Docker
docker-compose exec postgres psql -U marcus -d marcus_ai -f /docker-entrypoint-initdb.d/init.sql

# If native PostgreSQL
psql -U marcus -d marcus_ai -f scripts/init_db.sql
```

### Option 2: Using Python (SQLAlchemy Models)

Create `src/database/models.py`:

```python
"""
SQLAlchemy ORM Models for Marcus AI
"""

from datetime import datetime
from typing import Optional, List
from sqlalchemy import Column, String, Text, DateTime, Boolean, Integer, Float, ForeignKey, JSON, Table, Index
from sqlalchemy.dialects.postgresql import UUID, JSONB
from sqlalchemy.orm import declarative_base, relationship
import uuid

Base = declarative_base()


class User(Base):
    __tablename__ = "users"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    username = Column(String(255), unique=True, nullable=False)
    email = Column(String(255), unique=True, nullable=False)
    password_hash = Column(String(255))
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    profile = relationship("Profile", back_populates="user", uselist=False)
    reflections = relationship("Reflection", back_populates="user")
    notes = relationship("Note", back_populates="user")
    interactions = relationship("UserInteraction", back_populates="user")
    conversations = relationship("Conversation", back_populates="user")


class Profile(Base):
    __tablename__ = "profiles"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), unique=True, nullable=False)
    name = Column(String(255))
    life_stage = Column(String(255))
    life_situation = Column(Text)
    primary_focus = Column(JSONB)
    virtues_to_develop = Column(JSONB)
    life_challenges = Column(JSONB)
    philosophy_practice = Column(JSONB)
    wisdom_preference = Column(String(255))
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    user = relationship("User", back_populates="profile")


class Reflection(Base):
    __tablename__ = "reflections"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    text = Column(Text, nullable=False)
    category = Column(String(255))
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    user = relationship("User", back_populates="reflections")

    # Indexes
    __table_args__ = (
        Index('idx_reflections_user_created', 'user_id', 'created_at', mysql_length=None),
    )


class Note(Base):
    __tablename__ = "notes"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    text = Column(Text, nullable=False)
    note_type = Column(String(50))
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    user = relationship("User", back_populates="notes")


class UserInteraction(Base):
    __tablename__ = "user_interactions"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="SET NULL"))
    query = Column(Text)
    query_length = Column(Integer)
    passage_id = Column(String(255))
    selected = Column(Boolean)
    feedback_score = Column(Float)
    time_of_day = Column(String(10))
    timestamp = Column(DateTime, default=datetime.utcnow)

    # Relationships
    user = relationship("User", back_populates="interactions")


class Conversation(Base):
    __tablename__ = "conversations"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    title = Column(String(255))
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    user = relationship("User", back_populates="conversations")
    messages = relationship("ConversationMessage", back_populates="conversation")


class ConversationMessage(Base):
    __tablename__ = "conversation_messages"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    conversation_id = Column(UUID(as_uuid=True), ForeignKey("conversations.id", ondelete="CASCADE"), nullable=False)
    role = Column(String(20))  # 'user' or 'assistant'
    content = Column(Text, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)

    # Relationships
    conversation = relationship("Conversation", back_populates="messages")
```

Apply with Python:

```python
from src.database.postgres_client import engine, init_db
from src.database.models import Base

# Create all tables
init_db()
```

---

## 🧪 Test Connection

Create `test_db_connection.py`:

```python
#!/usr/bin/env python3
"""
Test PostgreSQL connection
"""

import os
from sqlalchemy import create_engine, text

DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "postgresql://marcus:marcus_dev_password@localhost:5432/marcus_ai"
)

try:
    engine = create_engine(DATABASE_URL)
    with engine.connect() as conn:
        result = conn.execute(text("SELECT version();"))
        version = result.fetchone()
        print(f"✅ Connected to PostgreSQL: {version[0]}")
        
        # Check tables
        result = conn.execute(text(
            "SELECT table_name FROM information_schema.tables WHERE table_schema='public';"
        ))
        tables = [row[0] for row in result.fetchall()]
        print(f"✅ Found {len(tables)} tables: {', '.join(tables)}")
except Exception as e:
    print(f"❌ Connection failed: {e}")
    exit(1)
```

Run:

```bash
python test_db_connection.py
```

---

## 🌐 Production Setup (AWS RDS)

### 1. Create RDS Instance

```bash
# Using AWS CLI
aws rds create-db-instance \
  --db-instance-identifier marcus-ai-db \
  --db-instance-class db.t3.micro \
  --engine postgres \
  --engine-version 15.0 \
  --master-username admin \
  --master-user-password your_secure_password_here \
  --allocated-storage 20 \
  --storage-type gp2 \
  --publicly-accessible false \
  --db-name marcus_ai \
  --backup-retention-period 30 \
  --enable-cloudwatch-logs-exports postgresql
```

### 2. Get Connection Info

```bash
aws rds describe-db-instances \
  --db-instance-identifier marcus-ai-db \
  --query 'DBInstances[0].[Endpoint.Address,Endpoint.Port]' \
  --output text
```

### 3. Set Production .env

```bash
# .env.production
DATABASE_URL=postgresql://admin:your_secure_password@marcus-ai-db.xxxxxxxxxxx.us-east-1.rds.amazonaws.com:5432/marcus_ai
ENVIRONMENT=production
DEBUG=false
```

### 4. Enable Automated Backups

```bash
aws rds modify-db-instance \
  --db-instance-identifier marcus-ai-db \
  --backup-retention-period 30 \
  --preferred-backup-window "03:00-04:00" \
  --apply-immediately
```

---

## 📝 Common Operations

### Backup

```bash
# Local backup
pg_dump marcus_ai > backup_$(date +%Y%m%d_%H%M%S).sql

# Restore
psql marcus_ai < backup_20240101_120000.sql
```

### Monitor

```bash
# Connect and check stats
psql -U marcus -d marcus_ai

# In psql:
SELECT * FROM pg_stat_user_tables;
```

### Migrate Data from Astra DB

See `DATABASE_ARCHITECTURE_ANALYSIS.md` Phase 2 for detailed migration scripts.

---

## 🆘 Troubleshooting

### Connection Refused

```bash
# Check if PostgreSQL is running
docker-compose ps  # or brew services list

# Check port
lsof -i :5432
```

### Authentication Failed

```bash
# Reset password (Docker)
docker-compose exec postgres psql -U postgres -c "ALTER USER marcus WITH PASSWORD 'new_password';"

# Update .env
DATABASE_URL=postgresql://marcus:new_password@localhost:5432/marcus_ai
```

### Database Locked

```bash
# Kill blocking connections
SELECT pg_terminate_backend(pid) FROM pg_stat_activity WHERE datname='marcus_ai';
```

---

## 📚 Next Steps

1. ✅ Get PostgreSQL running locally
2. ✅ Verify connection with test script
3. ✅ Load schema (SQL or SQLAlchemy)
4. ✅ Update application code to use PostgreSQL
5. ✅ Migrate data (follow DATABASE_ARCHITECTURE_ANALYSIS.md Phase 2)
6. ✅ Test thoroughly before production deployment

See `DATABASE_ARCHITECTURE_ANALYSIS.md` for complete migration path.
