# Database Consolidation - Quick Start Guide

**TL;DR**: Get PostgreSQL running and test it. Takes 5 minutes.

---

## ⚡ 5-Minute Setup (Docker)

```bash
# 1. Create docker-compose.yml in project root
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

volumes:
  postgres_data:
EOF

# 2. Start PostgreSQL
docker-compose up -d

# 3. Verify it's running
docker-compose ps

# 4. Test connection
docker-compose exec postgres psql -U marcus -d marcus_ai -c "SELECT version();"
```

✅ Done! PostgreSQL is running.

---

## 📋 Essential Files Created

### 1. **DATABASE_CONSOLIDATION_SUMMARY.md** 
- Executive summary, cost analysis, timeline

### 2. **DATABASE_ARCHITECTURE_ANALYSIS.md**
- Complete architecture reference
- Current state analysis
- Migration path (5 phases)
- Full SQL schema
- Implementation checklist

### 3. **DATABASE_SETUP_GUIDE.md**
- Docker, native PostgreSQL installation
- Schema creation (SQL & SQLAlchemy)
- Connection testing
- Production deployment

### 4. **DATABASE_QUICKSTART.md** (This file)
- 5-minute quick start
- Essential commands
- Common operations

---

## 🔧 Essential Commands

### Start/Stop PostgreSQL

```bash
# Start
docker-compose up -d

# Stop
docker-compose down

# Status
docker-compose ps
```

### Connect to PostgreSQL

```bash
# Interactive shell
docker-compose exec postgres psql -U marcus -d marcus_ai

# Or via Python
python test_db_connection.py
```

### Create Schema

**Option 1: SQL file (Recommended)**
```bash
# Create scripts/init_db.sql (see DATABASE_SETUP_GUIDE.md)
docker-compose exec postgres psql -U marcus -d marcus_ai -f /docker-entrypoint-initdb.d/init.sql
```

**Option 2: Python (SQLAlchemy)**
```python
from src.database.postgres_client import engine, init_db
from src.database.models import Base
init_db()  # Creates all tables
```

### Common Operations

```bash
# List tables
docker-compose exec postgres psql -U marcus -d marcus_ai -c "\dt"

# Check row counts
docker-compose exec postgres psql -U marcus -d marcus_ai -c "SELECT COUNT(*) FROM profiles;"

# Backup
docker-compose exec postgres pg_dump -U marcus marcus_ai > backup.sql

# Restore
docker-compose exec postgres psql -U marcus marcus_ai < backup.sql
```

---

## 🎯 Implementation Phases

| Phase | Duration | What | Status |
|---|---|---|---|
| **Phase 1** | 1-2 weeks | Planning & Setup | ⏳ Start here |
| **Phase 2** | 1 week | Data Migration | ⏳ After Phase 1 |
| **Phase 3** | 1-2 weeks | Code Updates | ⏳ After Phase 2 |
| **Phase 4** | 1 week | Testing & Validation | ⏳ After Phase 3 |
| **Phase 5** | 1 day | Production Deployment | ⏳ Final |

---

## ✅ Phase 1: Setup Checklist

- [ ] Read DATABASE_CONSOLIDATION_SUMMARY.md
- [ ] Decide: Option A (PostgreSQL) or Option B (Scalable)?
  - **Recommendation**: Option A
- [ ] Set up PostgreSQL locally (Docker or native)
- [ ] Test connection with `test_db_connection.py`
- [ ] Create database schema (SQL file)
- [ ] Verify tables created: `\dt` in psql
- [ ] Write one migration script for testing

---

## 📊 Database Schema Overview

```sql
users
├── profiles (one-to-one)
├── reflections (one-to-many)
├── notes (one-to-many)
├── conversations (one-to-many)
└── user_interactions (one-to-many, analytics)

stoic_passages (static, one-to-many in ChromaDB)
rag_retrievals (one-to-many, analytics)
analytics_metrics (time-series)
```

**See**: DATABASE_ARCHITECTURE_ANALYSIS.md for complete schema

---

## 🧪 Test Scripts

### Connection Test
```python
# test_db_connection.py
from sqlalchemy import create_engine, text

DATABASE_URL = "postgresql://marcus:marcus_dev_password@localhost:5432/marcus_ai"
engine = create_engine(DATABASE_URL)

with engine.connect() as conn:
    result = conn.execute(text("SELECT version();"))
    print(f"✅ {result.fetchone()[0]}")
```

Run: `python test_db_connection.py`

---

## 🚀 Migration Scripts Template

### Simple Profile Migration
```python
# scripts/migrate_profiles.py
from src.database.postgres_client import SessionLocal
from src.database.models import User, Profile

def migrate_profiles():
    session = SessionLocal()
    
    # Get from Astra DB
    astra_client = get_astra_client()
    astra_profiles = astra_client.get_collection("philosophical_profiles").find()
    
    # Insert into PostgreSQL
    for profile_data in astra_profiles:
        user = User(username=profile_data['user_id'], email=f"{profile_data['user_id']}@example.com")
        session.add(user)
        session.commit()
        
        profile = Profile(user_id=user.id, name=profile_data.get('name'))
        session.add(profile)
        session.commit()
    
    print(f"✅ Migrated {len(list(astra_profiles))} profiles")

if __name__ == "__main__":
    migrate_profiles()
```

---

## 📞 Quick Decision Matrix

**Choose Option A (PostgreSQL MVP) if:**
- ✅ You want to go to production soon
- ✅ You want simplicity over massive scale
- ✅ You want standard tech everyone knows
- ✅ You want cost savings

**Choose Option B (Scalable) if:**
- ✅ You expect 1000+ concurrent users immediately
- ✅ You need advanced analytics (time-series optimizations)
- ✅ You need separate read replicas
- ✅ You have budget for complex infrastructure

**Recommendation**: Option A (MVP) → Option B (if needed at scale)

---

## 🆘 Troubleshooting

### "Connection refused"
```bash
# Check if running
docker-compose ps

# Restart
docker-compose restart postgres
```

### "Database does not exist"
```bash
# Create it
docker-compose exec postgres createdb -U marcus marcus_ai
```

### "Permission denied"
```bash
# Reset password
docker-compose exec postgres psql -U postgres -c "ALTER USER marcus WITH PASSWORD 'marcus_dev_password';"
```

---

## 📚 Next Steps

1. ✅ This Quick Start (5 minutes)
2. ⏳ Read DATABASE_CONSOLIDATION_SUMMARY.md (10 minutes)
3. ⏳ Read DATABASE_SETUP_GUIDE.md (15 minutes)
4. ⏳ Follow Phase 1 in DATABASE_ARCHITECTURE_ANALYSIS.md (implementation)

---

## 🎓 Reference Documents

| Document | Purpose | Read Time |
|---|---|---|
| DATABASE_CONSOLIDATION_SUMMARY.md | Executive overview | 10 min |
| DATABASE_ARCHITECTURE_ANALYSIS.md | Complete reference | 30 min |
| DATABASE_SETUP_GUIDE.md | Practical setup | 20 min |
| DATABASE_QUICKSTART.md (this) | Quick commands | 5 min |

---

## 💡 Pro Tips

1. **Always backup before migration**
   ```bash
   docker-compose exec postgres pg_dump -U marcus marcus_ai > backup_$(date +%Y%m%d).sql
   ```

2. **Test migrations in staging first**
   ```bash
   # Use separate docker-compose for staging
   docker-compose -f docker-compose.staging.yml up -d
   ```

3. **Use feature flags for gradual rollout**
   ```python
   if os.getenv("USE_POSTGRES"):
       db = PostgresClient()
   else:
       db = AstraClient()  # Fallback
   ```

4. **Monitor for data integrity**
   ```sql
   SELECT COUNT(*) FROM users;
   SELECT COUNT(*) FROM profiles;
   -- Compare with Astra DB counts
   ```

---

## 🎯 Success Criteria

After setup, you should have:
- ✅ PostgreSQL running locally
- ✅ Database connection working
- ✅ Schema created
- ✅ Test script passing
- ✅ First migration script working

---

**Status**: Ready to start Phase 1  
**Last Updated**: October 26, 2025  
**Questions?**: See the detailed documentation files above
