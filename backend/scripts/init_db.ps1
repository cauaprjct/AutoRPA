# AutoRPA Studio - Database Initialization Script (PowerShell)
# This script runs Alembic migrations and seeds the database

Write-Host "============================================================" -ForegroundColor Cyan
Write-Host "🚀 AutoRPA Studio - Database Initialization" -ForegroundColor Cyan
Write-Host "============================================================" -ForegroundColor Cyan
Write-Host ""

# Get the backend directory
$BackendDir = Split-Path -Parent $PSScriptRoot

# Check if .env file exists
$EnvFile = Join-Path $BackendDir ".env"
if (-not (Test-Path $EnvFile)) {
    Write-Host "❌ ERROR: .env file not found" -ForegroundColor Red
    Write-Host "   Expected location: $EnvFile" -ForegroundColor Red
    Write-Host ""
    Write-Host "Please create a .env file:" -ForegroundColor Yellow
    Write-Host "  1. Copy .env.example to .env" -ForegroundColor Yellow
    Write-Host "  2. Update DATABASE_URL and other settings" -ForegroundColor Yellow
    Write-Host ""
    exit 1
}

Write-Host "✅ Found .env file at $EnvFile" -ForegroundColor Green
Write-Host ""

# Step 1: Run Alembic migrations
Write-Host "============================================================" -ForegroundColor Cyan
Write-Host "Step 1: Running database migrations" -ForegroundColor Cyan
Write-Host "============================================================" -ForegroundColor Cyan
Write-Host ""

Push-Location $BackendDir
try {
    Write-Host "🔧 Running: alembic upgrade head" -ForegroundColor Yellow
    poetry run alembic upgrade head
    
    if ($LASTEXITCODE -ne 0) {
        Write-Host ""
        Write-Host "❌ ERROR: Migration failed" -ForegroundColor Red
        Write-Host "   Please check the error messages above" -ForegroundColor Red
        Write-Host ""
        Write-Host "Common issues:" -ForegroundColor Yellow
        Write-Host "  - PostgreSQL is not running" -ForegroundColor Yellow
        Write-Host "  - DATABASE_URL is incorrect in .env" -ForegroundColor Yellow
        Write-Host "  - Database does not exist" -ForegroundColor Yellow
        Write-Host ""
        exit 1
    }
    
    Write-Host ""
    Write-Host "✅ Migrations completed successfully" -ForegroundColor Green
    Write-Host ""
    
    # Step 2: Seed the database
    Write-Host "============================================================" -ForegroundColor Cyan
    Write-Host "Step 2: Seeding database with initial data" -ForegroundColor Cyan
    Write-Host "============================================================" -ForegroundColor Cyan
    Write-Host ""
    
    Write-Host "🔧 Running: python scripts/seed_data.py" -ForegroundColor Yellow
    poetry run python scripts/seed_data.py
    
    if ($LASTEXITCODE -ne 0) {
        Write-Host ""
        Write-Host "❌ ERROR: Seeding failed" -ForegroundColor Red
        Write-Host "   Please check the error messages above" -ForegroundColor Red
        Write-Host ""
        exit 1
    }
    
    Write-Host ""
    Write-Host "============================================================" -ForegroundColor Cyan
    Write-Host "✅ Database initialization completed successfully!" -ForegroundColor Green
    Write-Host "============================================================" -ForegroundColor Cyan
    Write-Host ""
    Write-Host "Next steps:" -ForegroundColor Yellow
    Write-Host "  1. Start the backend server:" -ForegroundColor Yellow
    Write-Host "     poetry run uvicorn src.main:app --reload" -ForegroundColor Cyan
    Write-Host ""
    Write-Host "  2. Access the API documentation:" -ForegroundColor Yellow
    Write-Host "     http://localhost:8000/docs" -ForegroundColor Cyan
    Write-Host ""
    Write-Host "  3. Login with default credentials:" -ForegroundColor Yellow
    Write-Host "     Email: admin@autorpa.local" -ForegroundColor Cyan
    Write-Host "     Password: admin123" -ForegroundColor Cyan
    Write-Host ""
}
finally {
    Pop-Location
}
