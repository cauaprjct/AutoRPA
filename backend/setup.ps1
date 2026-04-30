# AutoRPA Studio Backend Setup Script for Windows
# Run this script in PowerShell: .\setup.ps1

Write-Host "=== AutoRPA Studio Backend Setup ===" -ForegroundColor Cyan

# Check Python version
Write-Host "`nChecking Python version..." -ForegroundColor Yellow
$pythonVersion = python --version 2>&1
if ($pythonVersion -match "Python 3\.12") {
    Write-Host "✓ Python 3.12 found: $pythonVersion" -ForegroundColor Green
} else {
    Write-Host "✗ Python 3.12 not found. Please install Python 3.12 from python.org" -ForegroundColor Red
    exit 1
}

# Check Poetry
Write-Host "`nChecking Poetry..." -ForegroundColor Yellow
$poetryInstalled = Get-Command poetry -ErrorAction SilentlyContinue
if ($poetryInstalled) {
    $poetryVersion = poetry --version
    Write-Host "✓ Poetry found: $poetryVersion" -ForegroundColor Green
} else {
    Write-Host "✗ Poetry not found. Installing Poetry..." -ForegroundColor Yellow
    (Invoke-WebRequest -Uri https://install.python-poetry.org -UseBasicParsing).Content | python -
    Write-Host "✓ Poetry installed. Please restart your terminal and run this script again." -ForegroundColor Green
    Write-Host "  Add to PATH: %APPDATA%\Python\Scripts" -ForegroundColor Cyan
    exit 0
}

# Install dependencies
Write-Host "`nInstalling dependencies with Poetry..." -ForegroundColor Yellow
poetry install
if ($LASTEXITCODE -eq 0) {
    Write-Host "✓ Dependencies installed successfully" -ForegroundColor Green
} else {
    Write-Host "✗ Failed to install dependencies" -ForegroundColor Red
    exit 1
}

# Install Playwright browsers
Write-Host "`nInstalling Playwright browsers..." -ForegroundColor Yellow
poetry run playwright install chromium
if ($LASTEXITCODE -eq 0) {
    Write-Host "✓ Playwright browsers installed" -ForegroundColor Green
} else {
    Write-Host "✗ Failed to install Playwright browsers" -ForegroundColor Red
}

# Setup .env file
Write-Host "`nSetting up environment variables..." -ForegroundColor Yellow
if (Test-Path .env) {
    Write-Host "✓ .env file already exists" -ForegroundColor Green
} else {
    Copy-Item .env.example .env
    Write-Host "✓ Created .env file from .env.example" -ForegroundColor Green
    Write-Host "  Please edit .env file with your configuration" -ForegroundColor Cyan
}

Write-Host "`n=== Setup Complete ===" -ForegroundColor Cyan
Write-Host "`nNext steps:" -ForegroundColor Yellow
Write-Host "1. Edit .env file with your configuration"
Write-Host "2. Ensure PostgreSQL is running and database is created"
Write-Host "3. Ensure Redis is running"
Write-Host "4. Run: poetry run uvicorn src.main:app --reload"
Write-Host "`nAPI will be available at: http://localhost:8000" -ForegroundColor Green
Write-Host "API docs at: http://localhost:8000/docs" -ForegroundColor Green
