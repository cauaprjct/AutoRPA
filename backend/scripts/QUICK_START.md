# Quick Start - Database Initialization

## TL;DR

```bash
# 1. Install Poetry (if not installed)
(Invoke-WebRequest -Uri https://install.python-poetry.org -UseBasicParsing).Content | python -

# 2. Install dependencies
cd backend
poetry install

# 3. Ensure PostgreSQL is running and database exists
# (See "Database Setup" below if needed)

# 4. Initialize database
make db-init
# or: poetry run python scripts/init_db.py

# 5. Login with default credentials
# Email: admin@autorpa.local
# Password: admin123
```

## Database Setup (If Needed)

### Create Database

```sql
-- Connect to PostgreSQL
psql -U postgres

-- Create database and user
CREATE DATABASE autorpa_db;
CREATE USER autorpa WITH PASSWORD 'autorpa_password';
GRANT ALL PRIVILEGES ON DATABASE autorpa_db TO autorpa;
\q
```

### Or Use Docker

```bash
docker run -d \
  --name autorpa-postgres \
  -e POSTGRES_DB=autorpa_db \
  -e POSTGRES_USER=autorpa \
  -e POSTGRES_PASSWORD=autorpa_password \
  -p 5432:5432 \
  postgres:16
```

## Verify Setup

```bash
# Check prerequisites
poetry run python scripts/check_prerequisites.py

# Should show all ✅ checks passed
```

## Commands Reference

```bash
# Initialize database (migrate + seed)
make db-init

# Run migrations only
make db-migrate

# Seed data only
make db-seed

# Reset database (drop + migrate + seed)
make db-reset

# Check prerequisites
poetry run python scripts/check_prerequisites.py
```

## Default Credentials

- **Email**: admin@autorpa.local
- **Password**: admin123
- **Tenant**: Default Organization
- **Role**: admin

⚠️ Change password in production!

## Verify Database

```bash
# Connect to database
psql -U autorpa -d autorpa_db

# List tables
\dt

# Check data
SELECT * FROM tenants;
SELECT id, email, role FROM users;

# Exit
\q
```

## Troubleshooting

| Issue | Solution |
|-------|----------|
| Poetry not found | Install Poetry and restart terminal |
| Packages not installed | Run `poetry install` |
| Database connection failed | Check PostgreSQL is running |
| Database doesn't exist | Create it with `createdb autorpa_db` |
| Permission denied | Check DATABASE_URL credentials |

## Files Overview

- `seed_data.py` - Main seeding script
- `init_db.py` - All-in-one initialization
- `init_db.ps1` - PowerShell version
- `check_prerequisites.py` - Environment check
- `TASK_2.3_GUIDE.md` - Full documentation
- `QUICK_START.md` - This file

## Need Help?

See `TASK_2.3_GUIDE.md` for comprehensive documentation.
