# AutoRPA Studio - Test Database Management Script (PowerShell)
# Provides convenient commands for managing the test database
# Requirements: 18.3

param(
    [Parameter(Position=0)]
    [string]$Command = "help",
    
    [Parameter(Position=1, ValueFromRemainingArguments=$true)]
    [string[]]$Args
)

# Script configuration
$ErrorActionPreference = "Stop"
$ProjectRoot = Split-Path -Parent (Split-Path -Parent $PSScriptRoot)

# Change to project root
Set-Location $ProjectRoot

# Function to print colored messages
function Write-Info {
    param([string]$Message)
    Write-Host "[INFO] $Message" -ForegroundColor Green
}

function Write-Warning-Custom {
    param([string]$Message)
    Write-Host "[WARN] $Message" -ForegroundColor Yellow
}

function Write-Error-Custom {
    param([string]$Message)
    Write-Host "[ERROR] $Message" -ForegroundColor Red
}

# Function to check if test database is running
function Test-IsRunning {
    $output = docker-compose -f docker-compose.test.yml ps 2>&1
    return $output -match "postgres-test.*Up"
}

# Function to check if test database is healthy
function Test-IsHealthy {
    $output = docker-compose -f docker-compose.test.yml ps 2>&1
    return $output -match "postgres-test.*healthy"
}

# Start test database
function Start-TestDatabase {
    Write-Info "Starting test database..."
    
    if (Test-IsRunning) {
        Write-Warning-Custom "Test database is already running"
        return
    }
    
    docker-compose -f docker-compose.test.yml up -d
    
    Write-Info "Waiting for test database to be healthy..."
    $maxAttempts = 30
    $attempt = 0
    
    while ($attempt -lt $maxAttempts) {
        if (Test-IsHealthy) {
            Write-Info "Test database is ready!"
            return
        }
        
        $attempt++
        Write-Host "." -NoNewline
        Start-Sleep -Seconds 1
    }
    
    Write-Host ""
    Write-Error-Custom "Test database failed to become healthy after $maxAttempts seconds"
    Write-Info "Check logs with: docker-compose -f docker-compose.test.yml logs postgres-test"
    exit 1
}

# Stop test database
function Stop-TestDatabase {
    Write-Info "Stopping test database..."
    docker-compose -f docker-compose.test.yml stop
    Write-Info "Test database stopped"
}

# Stop and remove test database (with volumes)
function Remove-TestDatabase {
    Write-Info "Stopping and removing test database..."
    docker-compose -f docker-compose.test.yml down -v
    Write-Info "Test database removed (all data cleared)"
}

# Restart test database
function Restart-TestDatabase {
    Write-Info "Restarting test database..."
    Stop-TestDatabase
    Start-TestDatabase
}

# Show test database status
function Show-Status {
    Write-Info "Test database status:"
    docker-compose -f docker-compose.test.yml ps
}

# Show test database logs
function Show-Logs {
    Write-Info "Test database logs:"
    docker-compose -f docker-compose.test.yml logs postgres-test
}

# Follow test database logs
function Show-LogsFollow {
    Write-Info "Following test database logs (Ctrl+C to stop):"
    docker-compose -f docker-compose.test.yml logs -f postgres-test
}

# Connect to test database with psql
function Connect-TestDatabase {
    Write-Info "Connecting to test database..."
    
    if (-not (Test-IsRunning)) {
        Write-Error-Custom "Test database is not running. Start it with: .\test_db.ps1 start"
        exit 1
    }
    
    docker exec -it autorpa-postgres-test psql -U autorpa -d autorpa_test
}

# Reset test database (stop, remove, start)
function Reset-TestDatabase {
    Write-Info "Resetting test database..."
    Remove-TestDatabase
    Start-TestDatabase
}

# Run tests with test database
function Invoke-Tests {
    param([string[]]$TestArgs)
    
    Write-Info "Running tests..."
    
    # Start test database if not running
    if (-not (Test-IsRunning)) {
        Write-Info "Test database not running, starting it..."
        Start-TestDatabase
    }
    
    # Wait for database to be healthy
    if (-not (Test-IsHealthy)) {
        Write-Info "Waiting for test database to be healthy..."
        $maxAttempts = 30
        $attempt = 0
        
        while ($attempt -lt $maxAttempts) {
            if (Test-IsHealthy) {
                break
            }
            
            $attempt++
            Start-Sleep -Seconds 1
        }
        
        if (-not (Test-IsHealthy)) {
            Write-Error-Custom "Test database is not healthy"
            exit 1
        }
    }
    
    # Run tests
    Set-Location backend
    Write-Info "Running pytest..."
    
    if ($TestArgs) {
        pytest @TestArgs
    } else {
        pytest
    }
    
    Set-Location $ProjectRoot
}

# Show help
function Show-Help {
    @"
AutoRPA Studio - Test Database Management Script (PowerShell)

Usage: .\test_db.ps1 <command> [options]

Commands:
    start           Start test database
    stop            Stop test database (keeps data)
    down            Stop and remove test database (clears all data)
    restart         Restart test database
    reset           Reset test database (down + start)
    status          Show test database status
    logs            Show test database logs
    logs-follow     Follow test database logs (Ctrl+C to stop)
    connect         Connect to test database with psql
    test [args]     Run tests (starts database if needed)
    help            Show this help message

Examples:
    # Start test database
    .\test_db.ps1 start

    # Run all tests
    .\test_db.ps1 test

    # Run specific test file
    .\test_db.ps1 test tests/integration/test_auth_endpoints.py

    # Run tests with coverage
    .\test_db.ps1 test --cov=src --cov-report=html

    # Run only unit tests
    .\test_db.ps1 test -m unit

    # Connect to test database
    .\test_db.ps1 connect

    # Reset test database (clean slate)
    .\test_db.ps1 reset

    # Stop and cleanup
    .\test_db.ps1 down

Environment Variables:
    TEST_POSTGRES_USER      Test database user (default: autorpa)
    TEST_POSTGRES_PASSWORD  Test database password (default: autorpa_test_password)
    TEST_POSTGRES_DB        Test database name (default: autorpa_test)
    TEST_POSTGRES_PORT      Test database port (default: 5433)

Requirements: 18.3
"@
}

# Main command dispatcher
switch ($Command.ToLower()) {
    "start" {
        Start-TestDatabase
    }
    "stop" {
        Stop-TestDatabase
    }
    "down" {
        Remove-TestDatabase
    }
    "restart" {
        Restart-TestDatabase
    }
    "reset" {
        Reset-TestDatabase
    }
    "status" {
        Show-Status
    }
    "logs" {
        Show-Logs
    }
    "logs-follow" {
        Show-LogsFollow
    }
    "connect" {
        Connect-TestDatabase
    }
    "test" {
        Invoke-Tests -TestArgs $Args
    }
    "help" {
        Show-Help
    }
    default {
        Write-Error-Custom "Unknown command: $Command"
        Write-Host ""
        Show-Help
        exit 1
    }
}

