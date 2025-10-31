# Database Quick Start Guide

## PostgreSQL Local Development Setup

### Prerequisites
- Docker & Docker Compose installed
- Port 5432 available

### Quick Start (Recommended)

1. **Start PostgreSQL via Docker**:
```bash
docker-compose up -d postgres
```

2. **Verify Connection**:
```bash
python3 test_db_connection.py
```

Expected output:
```
✅ Connected!
PostgreSQL: PostgreSQL 15.x...
✅ Tables found: 0
```

### Credentials
- **Username**: `marcus`
- **Password**: `marcus_dev_2025`
- **Database**: `marcus_ai`
- **Host**: `localhost:5432`

### Environment Setup

Create a `.env` file from the example:
```bash
cp env.example .env
```

The `.env` should contain:
```env
DATABASE_URL=postgresql://marcus:marcus_dev_2025@localhost:5432/marcus_ai
DEBUG=False
ENVIRONMENT=development
```

### Troubleshooting

**Error: "password authentication failed"**
- Check the password matches docker-compose.yml: `marcus_dev_2025`
- Verify PostgreSQL is running: `docker ps | grep marcus-postgres`
- Check the DATABASE_URL environment variable

**Error: "connection refused"**
- PostgreSQL container may not be running
- Start it: `docker-compose up -d postgres`
- Wait 10-15 seconds for it to be ready

**Error: "port 5432 already in use"**
- Change port in docker-compose.yml to `5433:5432`
- Update DATABASE_URL accordingly

### Database Schema

The application uses SQLAlchemy ORM. Check `database/schema.sql` for the full schema.

### AstraDB (Production Alternative)

For production, use AstraDB instead. Set these environment variables:
```env
ASTRA_DB_TOKEN=your_token
ASTRA_DB_API_ENDPOINT=https://your-endpoint.apps.astra.datastax.com
ASTRA_DB_NAMESPACE=marcus_ai
```

### Stopping the Database

```bash
docker-compose down
```

To remove data:
```bash
docker-compose down -v
```
