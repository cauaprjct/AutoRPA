# AutoRPA Studio - Quick Start Script (PowerShell)
# This script helps you get started with AutoRPA Studio using Docker Compose

$ErrorActionPreference = "Stop"

Write-Host "🚀 AutoRPA Studio - Quick Start" -ForegroundColor Cyan
Write-Host "================================" -ForegroundColor Cyan
Write-Host ""

# Check if Docker is installed
try {
    $dockerVersion = docker --version
    Write-Host "✅ Docker found: $dockerVersion" -ForegroundColor Green
} catch {
    Write-Host "❌ Error: Docker is not installed" -ForegroundColor Red
    Write-Host "Please install Docker Desktop from https://docs.docker.com/desktop/install/windows-install/" -ForegroundColor Yellow
    exit 1
}

# Check if Docker Compose is available
try {
    $composeVersion = docker compose version
    Write-Host "✅ Docker Compose found: $composeVersion" -ForegroundColor Green
} catch {
    Write-Host "❌ Error: Docker Compose is not available" -ForegroundColor Red
    Write-Host "Please update Docker Desktop to get Docker Compose v2" -ForegroundColor Yellow
    exit 1
}

Write-Host ""

# Check if .env file exists
if (-not (Test-Path .env)) {
    Write-Host "📝 Creating .env file from .env.example..." -ForegroundColor Yellow
    Copy-Item .env.example .env
    Write-Host "✅ .env file created" -ForegroundColor Green
    Write-Host ""
    Write-Host "⚠️  IMPORTANT: Please edit .env and configure:" -ForegroundColor Yellow
    Write-Host "   - JWT_SECRET (generate a strong secret key)" -ForegroundColor Yellow
    Write-Host "   - POSTGRES_PASSWORD (set a secure password)" -ForegroundColor Yellow
    Write-Host "   - LLM_API_KEY (if using AI features)" -ForegroundColor Yellow
    Write-Host ""
    Read-Host "Press Enter to continue after editing .env, or Ctrl+C to exit"
}

Write-Host "🔨 Building Docker images..." -ForegroundColor Cyan
docker compose build

Write-Host ""
Write-Host "🚀 Starting services..." -ForegroundColor Cyan
docker compose up -d

Write-Host ""
Write-Host "⏳ Waiting for services to be healthy..." -ForegroundColor Yellow
Write-Host "   This may take a few minutes on first run..." -ForegroundColor Yellow

# Wait for services to be healthy
$maxAttempts = 60
$attempt = 0

while ($attempt -lt $maxAttempts) {
    $psOutput = docker compose ps
    $healthyCount = ($psOutput | Select-String -Pattern "healthy" -AllMatches).Matches.Count
    $totalServices = 4
    
    Write-Host "   Services healthy: $healthyCount/$totalServices" -ForegroundColor Yellow
    
    if ($healthyCount -eq $totalServices) {
        Write-Host ""
        Write-Host "✅ All services are healthy!" -ForegroundColor Green
        break
    }
    
    $attempt++
    Start-Sleep -Seconds 5
}

if ($attempt -eq $maxAttempts) {
    Write-Host ""
    Write-Host "⚠️  Warning: Services took longer than expected to start" -ForegroundColor Yellow
    Write-Host "   Check logs with: docker compose logs" -ForegroundColor Yellow
}

Write-Host ""
Write-Host "🎉 AutoRPA Studio is ready!" -ForegroundColor Green
Write-Host "================================" -ForegroundColor Cyan
Write-Host ""
Write-Host "📱 Access the application:" -ForegroundColor Cyan
Write-Host "   Frontend:  http://localhost:3000" -ForegroundColor White
Write-Host "   Backend:   http://localhost:8000" -ForegroundColor White
Write-Host "   API Docs:  http://localhost:8000/docs" -ForegroundColor White
Write-Host ""
Write-Host "📊 Useful commands:" -ForegroundColor Cyan
Write-Host "   View logs:        docker compose logs -f" -ForegroundColor White
Write-Host "   Stop services:    docker compose stop" -ForegroundColor White
Write-Host "   Restart services: docker compose restart" -ForegroundColor White
Write-Host "   Remove all:       docker compose down -v" -ForegroundColor White
Write-Host ""
Write-Host "📖 For more information, see README.md" -ForegroundColor Cyan
