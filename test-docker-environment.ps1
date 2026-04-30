# AutoRPA Studio - Docker Environment Test Script
# Task 5.5: Test complete Docker environment
# Requirements: 16.3, 16.4, 16.5, 16.10

Write-Host "========================================" -ForegroundColor Cyan
Write-Host "AutoRPA Studio - Docker Environment Test" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

# Check if Docker is available
Write-Host "[1/8] Checking Docker availability..." -ForegroundColor Yellow
try {
    $dockerVersion = docker --version
    Write-Host "✓ Docker is available: $dockerVersion" -ForegroundColor Green
} catch {
    Write-Host "✗ Docker is not available. Please install Docker Desktop." -ForegroundColor Red
    Write-Host "  Download from: https://www.docker.com/products/docker-desktop" -ForegroundColor Yellow
    exit 1
}

# Check if .env file exists
Write-Host ""
Write-Host "[2/8] Checking .env file..." -ForegroundColor Yellow
if (Test-Path ".env") {
    Write-Host "✓ .env file exists" -ForegroundColor Green
} else {
    Write-Host "✗ .env file not found. Creating from .env.example..." -ForegroundColor Yellow
    Copy-Item .env.example .env
    Write-Host "✓ .env file created. Please review and update if needed." -ForegroundColor Green
}

# Stop any existing containers
Write-Host ""
Write-Host "[3/8] Stopping existing containers..." -ForegroundColor Yellow
docker compose down 2>$null
Write-Host "✓ Existing containers stopped" -ForegroundColor Green

# Build and start services
Write-Host ""
Write-Host "[4/8] Building and starting Docker services..." -ForegroundColor Yellow
Write-Host "  This may take several minutes on first run..." -ForegroundColor Cyan
$buildOutput = docker compose up -d --build 2>&1
if ($LASTEXITCODE -eq 0) {
    Write-Host "✓ All services started successfully" -ForegroundColor Green
} else {
    Write-Host "✗ Failed to start services" -ForegroundColor Red
    Write-Host $buildOutput
    exit 1
}

# Wait for services to be healthy
Write-Host ""
Write-Host "[5/8] Waiting for services to be healthy..." -ForegroundColor Yellow
Write-Host "  Waiting 30 seconds for services to initialize..." -ForegroundColor Cyan
Start-Sleep -Seconds 30

# Check service status
Write-Host ""
Write-Host "[6/8] Checking service status..." -ForegroundColor Yellow
$services = docker compose ps --format json | ConvertFrom-Json
foreach ($service in $services) {
    $name = $service.Service
    $status = $service.State
    if ($status -eq "running") {
        Write-Host "  ✓ $name is running" -ForegroundColor Green
    } else {
        Write-Host "  ✗ $name is $status" -ForegroundColor Red
    }
}

# Test frontend accessibility
Write-Host ""
Write-Host "[7/8] Testing service endpoints..." -ForegroundColor Yellow

Write-Host "  Testing frontend at http://localhost:3000..." -ForegroundColor Cyan
try {
    $frontendResponse = Invoke-WebRequest -Uri "http://localhost:3000" -TimeoutSec 10 -UseBasicParsing
    if ($frontendResponse.StatusCode -eq 200) {
        Write-Host "  ✓ Frontend is accessible (HTTP $($frontendResponse.StatusCode))" -ForegroundColor Green
    } else {
        Write-Host "  ✗ Frontend returned HTTP $($frontendResponse.StatusCode)" -ForegroundColor Red
    }
} catch {
    Write-Host "  ✗ Frontend is not accessible: $($_.Exception.Message)" -ForegroundColor Red
}

Write-Host "  Testing frontend health endpoint..." -ForegroundColor Cyan
try {
    $frontendHealth = Invoke-RestMethod -Uri "http://localhost:3000/api/health" -TimeoutSec 10
    Write-Host "  ✓ Frontend health check passed" -ForegroundColor Green
    Write-Host "    Status: $($frontendHealth.status)" -ForegroundColor Gray
} catch {
    Write-Host "  ✗ Frontend health check failed: $($_.Exception.Message)" -ForegroundColor Red
}

Write-Host "  Testing backend at http://localhost:8000..." -ForegroundColor Cyan
try {
    $backendResponse = Invoke-WebRequest -Uri "http://localhost:8000" -TimeoutSec 10 -UseBasicParsing
    if ($backendResponse.StatusCode -eq 200) {
        Write-Host "  ✓ Backend is accessible (HTTP $($backendResponse.StatusCode))" -ForegroundColor Green
    } else {
        Write-Host "  ✗ Backend returned HTTP $($backendResponse.StatusCode)" -ForegroundColor Red
    }
} catch {
    Write-Host "  ✗ Backend is not accessible: $($_.Exception.Message)" -ForegroundColor Red
}

Write-Host "  Testing backend health endpoint..." -ForegroundColor Cyan
try {
    $backendHealth = Invoke-RestMethod -Uri "http://localhost:8000/health" -TimeoutSec 10
    Write-Host "  ✓ Backend health check passed" -ForegroundColor Green
    Write-Host "    Status: $($backendHealth.status)" -ForegroundColor Gray
    Write-Host "    Database: $($backendHealth.database)" -ForegroundColor Gray
    Write-Host "    Redis: $($backendHealth.redis)" -ForegroundColor Gray
} catch {
    Write-Host "  ✗ Backend health check failed: $($_.Exception.Message)" -ForegroundColor Red
}

Write-Host "  Testing backend API docs at http://localhost:8000/docs..." -ForegroundColor Cyan
try {
    $docsResponse = Invoke-WebRequest -Uri "http://localhost:8000/docs" -TimeoutSec 10 -UseBasicParsing
    if ($docsResponse.StatusCode -eq 200) {
        Write-Host "  ✓ API documentation is accessible (HTTP $($docsResponse.StatusCode))" -ForegroundColor Green
    } else {
        Write-Host "  ✗ API documentation returned HTTP $($docsResponse.StatusCode)" -ForegroundColor Red
    }
} catch {
    Write-Host "  ✗ API documentation is not accessible: $($_.Exception.Message)" -ForegroundColor Red
}

# Display container logs summary
Write-Host ""
Write-Host "[8/8] Container logs summary..." -ForegroundColor Yellow
Write-Host "  Recent logs from each service:" -ForegroundColor Cyan
Write-Host ""
Write-Host "  --- Backend Logs ---" -ForegroundColor Cyan
docker compose logs --tail=10 backend
Write-Host ""
Write-Host "  --- Frontend Logs ---" -ForegroundColor Cyan
docker compose logs --tail=10 frontend
Write-Host ""
Write-Host "  --- PostgreSQL Logs ---" -ForegroundColor Cyan
docker compose logs --tail=10 postgres
Write-Host ""
Write-Host "  --- Redis Logs ---" -ForegroundColor Cyan
docker compose logs --tail=10 redis

# Summary
Write-Host ""
Write-Host "========================================" -ForegroundColor Cyan
Write-Host "Test Summary" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""
Write-Host "Services Status:" -ForegroundColor Yellow
docker compose ps

Write-Host ""
Write-Host "Next Steps:" -ForegroundColor Yellow
Write-Host "  1. Access frontend at: http://localhost:3000" -ForegroundColor Cyan
Write-Host "  2. Access backend at: http://localhost:8000" -ForegroundColor Cyan
Write-Host "  3. Access API docs at: http://localhost:8000/docs" -ForegroundColor Cyan
Write-Host "  4. View logs: docker compose logs -f [service-name]" -ForegroundColor Cyan
Write-Host "  5. Stop services: docker compose down" -ForegroundColor Cyan
Write-Host ""
Write-Host "========================================" -ForegroundColor Cyan
