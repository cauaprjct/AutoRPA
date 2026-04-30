# Database Scripts

This directory contains utility scripts for database management.

## seed_data.py

Seeds the database with initial data for development and testing.

### What it does

1. Creates a default tenant (organization): "Default Organization" with slug "default"
2. Creates a default admin user with credentials:
   - Email: `admin@autorpa.local`
   - Password: `admin123`
   - Role: `admin`

### Features

- **Idempotent**: Safe to run multiple times - checks if data exists before inserting
- **Async**: Uses async SQLAlchemy for database operations
- **Secure**: Hashes passwords using bcrypt with salt factor 12 (as per requirements)
- **Environment-aware**: Reads DATABASE_URL from .env file

### Prerequisites

1. PostgreSQL database must be running
2. Database migrations must be applied (`alembic upgrade head`)
3. Environment variables must be configured in `.env` file

### Usage

**With Poetry (recommended):**
```bash
cd backend
poetry run python scripts/seed_data.py
```

**With activated virtual environment:**
```bash
cd backend
poetry shell
python scripts/seed_data.py
```

**Direct Python (if dependencies are installed globally):**
```bash
cd backend
python scripts/seed_data.py
```

### Expected Output

```
============================================================
🌱 AutoRPA Studio - Database Seeding Script
============================================================

✅ Loaded environment variables from /path/to/backend/.env

🔗 Connecting to database: localhost:5432/autorpa_db
✅ Created tenant 'Default Organization' (ID: ...)
✅ Created admin user 'admin@autorpa.local' (ID: ...)
   Password: admin123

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

### Troubleshooting

**Error: DATABASE_URL environment variable not set**
- Make sure you have a `.env` file in the `backend/` directory
- Copy from `.env.example` if needed: `cp .env.example .env`
- Verify DATABASE_URL is set correctly

**Error: Connection refused**
- Make sure PostgreSQL is running
- Verify the connection details in DATABASE_URL
- Check if the database exists

**Error: relation "tenants" does not exist**
- Run database migrations first: `alembic upgrade head`

**Error: Tenant/User already exists**
- This is normal! The script is idempotent and will skip existing records
- The script will show "already exists" messages instead of creating duplicates

### Security Notes

⚠️ **IMPORTANT**: The default credentials are for development only!

In production:
1. Change the default admin password immediately after first login
2. Use strong, unique passwords
3. Consider using environment variables for initial admin credentials
4. Implement password rotation policies

### Customization

You can customize the default values by editing the constants at the top of `seed_data.py`:

```python
DEFAULT_TENANT_NAME = "Default Organization"
DEFAULT_TENANT_SLUG = "default"
DEFAULT_ADMIN_EMAIL = "admin@autorpa.local"
DEFAULT_ADMIN_PASSWORD = "admin123"
DEFAULT_ADMIN_FULL_NAME = "Admin User"
BCRYPT_SALT_ROUNDS = 12
```

Or pass them as environment variables:
```bash
export DEFAULT_ADMIN_EMAIL="your-email@example.com"
export DEFAULT_ADMIN_PASSWORD="your-secure-password"
python scripts/seed_data.py
```
