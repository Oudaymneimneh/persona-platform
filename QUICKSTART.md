# Marcus Aurelius AI - Quick Start Guide

## Prerequisites

- Python 3.9+
- Docker & Docker Compose
- Virtual environment activated

## 1. Clone & Setup

```bash
# Clone the project (if not already done)
git clone <repo-url>
cd marcus-ai-unified

# Create and activate virtual environment
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

## 2. Database Setup (PostgreSQL + Docker)

### Start PostgreSQL
```bash
docker-compose up -d postgres
```

This starts a PostgreSQL 15 container with:
- Username: `marcus`
- Password: `marcus_dev_2025`
- Database: `marcus_ai`
- Port: `5432`

### Verify Connection
```bash
python3 test_db_connection.py
```

You should see:
```
✅ Connected!
PostgreSQL: PostgreSQL 15.x...
✅ Tables found: 8
```

## 3. Environment Configuration

Copy the example environment file:
```bash
cp env.example .env
```

Edit `.env` and add your API keys:
```env
DATABASE_URL=postgresql://marcus:marcus_dev_2025@localhost:5432/marcus_ai
OPENAI_API_KEY=your_key_here          # Optional
ANTHROPIC_API_KEY=your_key_here       # Optional
LANGFLOW_API_URL=http://localhost:7860
DEBUG=False
ENVIRONMENT=development
```

## 4. Run the Application

```bash
# Make sure venv is activated
source venv/bin/activate

# Start the application
python3 -m src.main  # or however you run the main app
```

## 5. Stop the Database

```bash
docker-compose down
```

## Troubleshooting

### "Password authentication failed"
- Ensure PostgreSQL is running: `docker ps | grep marcus-postgres`
- Check password in `.env`: should be `marcus_dev_2025`
- Restart container: `docker-compose restart postgres`

### "Connection refused"
- PostgreSQL isn't running. Start it: `docker-compose up -d postgres`
- Wait 5-10 seconds for it to be ready

### "Port 5432 already in use"
- Change the port mapping in `docker-compose.yml`
- Update DATABASE_URL with new port

### Module not found errors
- Activate venv: `source venv/bin/activate`
- Reinstall deps: `pip install -r requirements.txt`

## Database Schema

The database includes these tables:
- `users` - User accounts
- `profiles` - User profiles
- `conversations` - Chat conversations
- `messages` - Chat messages
- `reflections` - User reflections/notes
- `notes` - Knowledge base notes
- `stoic_passages` - Marcus Aurelius quotes
- `analytics_events` - Activity tracking

## Next Steps

1. Read the [Database Quick Start](DATABASE_QUICKSTART.md) for more details
2. Check the [Architecture Documentation](docs/architecture/ARCHITECTURE.md)
3. Review [Implementation Guide](IMPLEMENTATION_GUIDE.md)

## Project Structure

```
marcus-ai-unified/
├── src/                 # Main source code
│   ├── core/           # Core logic (RAG, reasoning, etc)
│   ├── database/       # Database models & clients
│   ├── api/            # API routes
│   └── integrations/   # External integrations
├── config/             # Configuration files
├── data/               # Data directory (DB files, cache, etc)
├── tools/              # Tools & utilities
│   ├── production_dashboard/  # Analytics dashboard
│   └── etl_pipeline/          # Data processing
├── tests/              # Test suite
└── docker-compose.yml  # Docker configuration
```

## Documentation

- [Database Architecture](docs/architecture/DATABASE_ARCHITECTURE_ANALYSIS.md)
- [Production Dashboard](docs/architecture/PRODUCTION_DASHBOARD.md)
- [Deployment Guide](docs/guides/DEPLOYMENT_GUIDE.md)

---

**Status**: ✅ Ready to develop

Last updated: October 26, 2025

