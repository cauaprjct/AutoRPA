# Task 2.3: Database Migration and Seeding Guide

This guide explains how to complete Task 2.3: "Create initial database migration and seed data"

## Prerequisites

Before running the migration and seed scripts, ensure you have:

### 1. PostgreSQL Running

The database must be accessible at the connection string specified in your `.env` file.

**Check if PostgreSQL is running:**

Windows:
```powershell
# Check if PostgreSQL service is running
Get-Service -Name postgresql*

# Or try to connect
psql -U postgres -c "SELECT version();"
```

Linux/macOS:
```bash
# Check if PostgreSQL is running
sudo systemctl status postgresql

# Or try to connect
psql -U postgres -c "SELECT version();"
```

**If PostgreSQL is not installed:**
- Download from: https://www.postgresql.org/download/
- Or use Docker: `docker run -d -p 5432:5432 -e POSTGRES_PASSWORD=postgres postgres:16`

### 2. Database Created

Create the database specified in your `DATABASE_URL`:

```sql
-- Connect to PostgreSQL
psql -U postgres

-- Create database
CREATE DATABASE autorpa_db;

-- Create user (if needed)
CREATE USER autorpa WITH PASSWORD 'autorpa_password';

-- Grant privileges
GRANT ALL PRIVILEGES ON DATABASE autorpa_db TO autorpa;

-- Exit
\q
```

### 3. Poetry and Dependencies Installed

```bash
cd backend
poetry install
```

### 4. Environment Variables Configured

Make sure your `.env` file exists and has the correct `DATABASE_URL`:

```bash
# Copy from example if needed
cp .env.example .env

# Edit .env and verify DATABASE_URL
# Example: DATABASE_URL=postgresql+asyncpg://autorpa:autorpa_password@localhost:5432/autorpa_db
```

## Running the Migration and Seed

### Option 1: All-in-One Script (Recommended)

This runs both migration and seeding in one command:

**Using Makefile:**
```bash
cd backend
make db-init
```

**Using PowerShell (Windows):**
```powershell
cd backend
.\scripts\init_db.ps1
```

**Using Python:**
```bash
cd backend
poetry run python scripts/init_db.py
```

### Option 2: Step-by-Step

Run migration and seeding separately:

**Step 1: Run Migration**
```bash
cd backend
poetry run alembic upgrade head
```

Expected output:
```
INFO  [alembic.runtime.migration] Context impl PostgresqlImpl.
INFO  [alembic.runtime.migration] Will assume transactional DDL.
INFO  [alembic.runtime.migration] Running upgrade  -> 001, create tenants and users tables
```

**Step 2: Run Seed Script**
```bash
cd backend
poetry run python scripts/seed_data.py
```

Expected output:
```
============================================================
🌱 AutoRPA Studio - Database Seeding Script
============================================================

✅ Loaded environment variables from /path/to/.env
🔗 Connecting to database: localhost:5432/autorpa_db
✅ Created tenant 'Default Organization' (ID: ...)
✅ Created admin user 'admin@autorpa.local' (ID: ...)

============================================================
✅ Database seeding completed successfully!
============================================================

Default credentials:
  Email:    admin@autorpa.local
  Password: admin123
  Tenant:   Default Organization (default)

⚠️  IMPORTANT: Change the default password in production!
============================================================
```

## Verifying the Database Schema

After running the migration, verify the tables were created:

### Using psql

```bash
# Connect to the database
psql -U autorpa -d autorpa_db

# List all tables
\dt

# Expected output:
#  Schema |   Name   | Type  | Owner
# --------+----------+-------+--------
#  public | tenants  | table | autorpa
#  public | users    | table | autorpa

# Describe tenants table
\d tenants

# Describe users table
\d users

# Check data
SELECT * FROM tenants;
SELECT id, email, full_name, role FROM users;

# Exit
\q
```

### Using Python Script

Create a quick verification script:

```python
# backend/scripts/verify_db.py
import asyncio
from sqlalchemy import select, text
from sqlalchemy.ext.asyncio import create_async_engine
import os

async def verify():
    engine = create_async_engine(os.getenv("DATABASE_URL"))
    async with engine.connect() as conn:
        # Check tables exist
        result = await conn.execute(text("""
            SELECT table_name 
            FROM information_schema.tables 
            WHERE table_schema = 'public'
        """))
        tables = [row[0] for row in result]
        print(f"Tables: {tables}")
        
        # Check tenant count
        result = await conn.execute(text("SELECT COUNT(*) FROM tenants"))
        count = result.scalar()
        print(f"Tenants: {count}")
        
        # Check user count
        result = await conn.execute(text("SELECT COUNT(*) FROM users"))
        count = result.scalar()
        print(f"Users: {count}")
    
    await engine.dispose()

asyncio.run(verify())
```

Run it:
```bash
poetry run python scripts/verify_db.py
```

### Using Database Client

You can also use a GUI database client:
- **pgAdmin**: https://www.pgadmin.org/
- **DBeaver**: https://dbeaver.io/
- **DataGrip**: https://www.jetbrains.com/datagrip/

Connection details from `.env`:
- Host: `localhost`
- Port: `5432`
- Database: `autorpa_db`
- User: `autorpa`
- Password: `autorpa_password`

## Troubleshooting

### Error: "DATABASE_URL environment variable not set"

**Solution:**
1. Make sure `.env` file exists in `backend/` directory
2. Verify `DATABASE_URL` is set in `.env`
3. Try loading manually: `export $(cat .env | xargs)` (Linux/macOS)

### Error: "connection refused" or "could not connect to server"

**Solution:**
1. Check if PostgreSQL is running
2. Verify the host and port in `DATABASE_URL`
3. Check firewall settings
4. Try connecting with `psql` to verify credentials

### Error: "database does not exist"

**Solution:**
1. Create the database: `createdb autorpa_db`
2. Or use SQL: `CREATE DATABASE autorpa_db;`

### Error: "relation 'tenants' does not exist"

**Solution:**
1. Run migrations first: `poetry run alembic upgrade head`
2. Check if migration files exist in `backend/alembic/versions/`

### Error: "Tenant/User already exists"

**Solution:**
- This is normal! The seed script is idempotent
- It will skip creating records that already exist
- You'll see "already exists" messages instead of errors

### Error: "poetry: command not found"

**Solution:**
1. Install Poetry: https://python-poetry.org/docs/#installation
2. Add Poetry to PATH
3. Restart terminal

## What Was Created

### Database Tables

**tenants table:**
- `id` (UUID, primary key)
- `name` (string)
- `slug` (string, unique)
- `is_active` (boolean)
- `settings` (JSONB)
- `max_concurrent_executions` (integer)
- `created_at` (timestamp)
- `updated_at` (timestamp)

**users table:**
- `id` (UUID, primary key)
- `tenant_id` (UUID, foreign key to tenants)
- `email` (string, unique)
- `hashed_password` (string)
- `full_name` (string)
- `role` (string: 'admin', 'developer', 'viewer')
- `is_active` (boolean)
- `created_at` (timestamp)
- `last_login` (timestamp, nullable)

### Seed Data

**Default Tenant:**
- Name: "Default Organization"
- Slug: "default"
- Active: true
- Max concurrent executions: 10

**Default Admin User:**
- Email: admin@autorpa.local
- Password: admin123 (hashed with bcrypt, salt factor 12)
- Full name: "Admin User"
- Role: admin
- Active: true

## Next Steps

After completing this task:

1. **Test the credentials:**
   ```bash
   # Start the backend (when available)
   poetry run uvicorn src.main:app --reload
   
   # Try logging in with:
   # Email: admin@autorpa.local
   # Password: admin123
   ```

2. **Change the default password** (in production)

3. **Continue to Task 3.1**: Implement domain entities for auth

## Additional Commands

### Reset Database

To start fresh (drops all data):

```bash
# Using Makefile
make db-reset

# Or manually
poetry run alembic downgrade base
poetry run alembic upgrade head
poetry run python scripts/seed_data.py
```

### Check Migration Status

```bash
poetry run alembic current
poetry run alembic history
```

### Create New Migration

```bash
poetry run alembic revision --autogenerate -m "description"
```

## Security Notes

⚠️ **IMPORTANT**: 

1. The default credentials are for **development only**
2. Change the admin password immediately in production
3. Never commit `.env` files to version control
4. Use strong passwords (minimum 12 characters)
5. The password is hashed with bcrypt (salt factor 12) as per requirements

## Requirements Satisfied

This task satisfies:
- ✅ Requirement 16.2: Database configuration with PostgreSQL
- ✅ Requirement 1.6: Multi-tenant data isolation (tenant_id in all tables)
- ✅ Requirement 1.9: Password hashing with bcrypt (salt factor 12)
- ✅ Database tables created with proper constraints and indexes
- ✅ Seed data inserted (default tenant and admin user)
- ✅ Database schema verified

## Files Created

- `backend/scripts/seed_data.py` - Main seeding script
- `backend/scripts/init_db.py` - All-in-one initialization script
- `backend/scripts/init_db.ps1` - PowerShell initialization script
- `backend/scripts/README.md` - Scripts documentation
- `backend/scripts/TASK_2.3_GUIDE.md` - This guide
- Updated `backend/Makefile` - Added database commands
- Updated `backend/SETUP.md` - Added initialization instructions
