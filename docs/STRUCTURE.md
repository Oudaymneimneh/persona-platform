# Project Structure Guide

**Last Updated**: October 31, 2025  
**Status**: Organized and Cleaned ✅

## 📁 Root Directory

### Essential Files (Keep Here)
- `README.md` - Project overview
- `QUICKSTART.md` - Quick start guide  
- `CHANGELOG.md` - Version history
- `LICENSE` - License file
- `requirements.txt` - Python dependencies
- `docker-compose.yml` - Docker config
- `railway.json` - Railway deployment
- `env.example` / `env.template` - Environment templates

### Core Directories

```
persona-platform/
├── src/                    # Main application source code
│   ├── core/              # Core business logic
│   ├── api/               # API layer
│   ├── database/          # Database operations (PostgreSQL)
│   ├── extraction/        # Text extraction module (code + docs)
│   ├── integrations/      # External integrations
│   ├── models/           # Data models
│   └── utils/            # Utilities
│
├── config/                # Configuration files
├── database/              # Database resources (consolidated!)
│   ├── schemas/          # SQL schema files
│   ├── docs/             # Database documentation
│   └── migrations/       # Migration scripts
│
├── scripts/               # Utility scripts (organized by purpose)
│   ├── setup/            # Setup scripts
│   ├── deployment/        # Deployment scripts
│   ├── data-processing/  # Data extraction/processing
│   └── maintenance/       # Maintenance scripts
│
├── tests/                 # Test suite
│   ├── unit/             # Unit tests
│   ├── integration/     # Integration tests
│   └── scripts/           # Test utility scripts
│
├── tools/                 # Development tools
│   ├── production_dashboard/  # Streamlit dashboard
│   └── etl_pipeline/          # ETL pipeline
│
├── docs/                  # Documentation
│   ├── architecture/      # Architecture docs
│   ├── deployment/        # Deployment guides
│   ├── guides/            # How-to guides
│   └── planning/          # Planning docs
│
├── data/                  # Data storage
├── examples/              # Code examples
└── archive/               # Archived code
```

## 📋 Naming Conventions

### Clear, Consistent Naming

**Before (Confusing):**
- ❌ `database/` (schemas) vs `src/database/` (code) vs `docs/database/` (docs)
- ❌ `data-extraction/` (hyphenated, inconsistent)
- ❌ `scripts/testing/` (should be in tests/)
- ❌ `extraction/` (code) separate from `docs/extraction/` (docs)

**After (Clear):**
- ✅ `database/` → consolidated: `database/schemas/`, `database/docs/`, `database/migrations/`
- ✅ `data-processing/` → consistent underscore naming
- ✅ Test scripts → moved to `tests/scripts/`
- ✅ `src/extraction/` → code + docs together in `src/extraction/docs/`

## 🎯 Quick Reference

### Where to Find Things

**Database:**
- Schemas: `database/schemas/`
- Documentation: `database/docs/`
- Migrations: `database/migrations/`
- Code: `src/database/`

**Scripts:**
- Setup: `scripts/setup/`
- Deploy: `scripts/deployment/`
- Data processing: `scripts/data-processing/`
- Database: `database/migrations/`

**Documentation:**
- Architecture: `docs/architecture/`
- Deployment: `docs/deployment/`
- Guides: `docs/guides/`
- Planning: `docs/planning/`

**Tests:**
- Unit tests: `tests/unit/`
- Integration tests: `tests/integration/`
- Test utilities: `tests/scripts/`

## 📝 Key Changes Made

1. **Consolidated Database** - All database-related files in one `database/` folder:
   - `database/schemas/` - SQL schema files
   - `database/docs/` - Database documentation
   - `database/migrations/` - Migration scripts
   - `src/database/` - Database code

2. **Unified Extraction** - Extraction code and docs together:
   - `src/extraction/` - All extraction code
   - `src/extraction/docs/` - Extraction documentation

3. **Organized Scripts** - Clear purpose-based folders:
   - `scripts/setup/` - Setup scripts
   - `scripts/deployment/` - Deployment scripts
   - `scripts/data-processing/` - Data processing scripts

4. **Moved Test Scripts** - Test-related scripts to `tests/scripts/`

5. **Removed Empty Folders** - Cleaned up redundant directories

---

**Result**: Clear, consistent naming makes it easy to find what you need!
