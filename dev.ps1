# AutoRPA Studio - Development Helper Script (PowerShell)
# Simplifies common development tasks on Windows

param(
    [Parameter(Position=0)]
    [string]$Command = "help",
    
    [Parameter(Position=1)]
    [string]$Arg1 = "",
    
    [Parameter(Position=2)]
    [string]$Arg2 = ""
)

# Docker Compose command
$DC = "docker-compose -f docker-compose.yml -f docker-compose.dev.yml"

# Helper functions
function Print-Success {
    param([string]$Message)
    Write-Host "✓ $Message" -ForegroundColor Green
}

function Print-Error {
    param([string]$Message)
    Write-Host "✗ $Message" -ForegroundColor Red
}

function Print-Info {
    param([string]$Message)
    Write-Host "ℹ $Message" -ForegroundColor Yellow
}

# Command functions
function Start-Dev {
    Print-Info "Starting development environment..."
    Invoke-Expression "$DC up -d"
    Print-Success "Development environment started!"
    Write-Host ""
    Print-Info "Services available at:"
    Write-Host "  Frontend:  http://localhost:3000"
    Write-Host "  Backend:   http://localhost:8000"
    Write-Host "  API Docs:  http://localhost:8000/docs"
    Write-Host "  PostgreSQL: localhost:5432"
    Write-Host "  Redis:     localhost:6379"
}

function Stop-Dev {
    Print-Info "Stopping development environment..."
    Invoke-Expression "$DC down"
    Print-Success "Development environment stopped!"
}

function Restart-Dev {
    Print-Info "Restarting development environment..."
    Invoke-Expression "$DC restart"
    Print-Success "Development environment restarted!"
}

function Show-Logs {
    param([string]$Service)
    if ([string]::IsNullOrEmpty($Service)) {
        Invoke-Expression "$DC logs -f"
    } else {
        Invoke-Expression "$DC logs -f $Service"
    }
}

function Open-Shell {
    param([string]$Service = "backend")
    switch ($Service) {
        "backend" {
            Invoke-Expression "$DC exec backend bash"
        }
        "frontend" {
            Invoke-Expression "$DC exec frontend sh"
        }
        "postgres" {
            Invoke-Expression "$DC exec postgres psql -U autorpa -d autorpa_db"
        }
        "redis" {
            Invoke-Expression "$DC exec redis redis-cli"
        }
        default {
            Print-Error "Unknown service: $Service"
            Write-Host "Available services: backend, frontend, postgres, redis"
            exit 1
        }
    }
}

function Run-Tests {
    param([string]$Service = "backend")
    switch ($Service) {
        "backend" {
            Print-Info "Running backend tests..."
            Invoke-Expression "$DC exec backend poetry run pytest"
        }
        "frontend" {
            Print-Info "Running frontend tests..."
            Invoke-Expression "$DC exec frontend pnpm test"
        }
        default {
            Print-Error "Unknown service: $Service"
            Write-Host "Available services: backend, frontend"
            exit 1
        }
    }
}

function Run-Migrate {
    param(
        [string]$Action = "upgrade",
        [string]$Message = "migration"
    )
    switch ($Action) {
        "upgrade" {
            Print-Info "Running database migrations..."
            Invoke-Expression "$DC exec backend poetry run alembic upgrade head"
            Print-Success "Migrations completed!"
        }
        "downgrade" {
            Print-Info "Downgrading database..."
            Invoke-Expression "$DC exec backend poetry run alembic downgrade -1"
            Print-Success "Downgrade completed!"
        }
        "create" {
            Print-Info "Creating new migration: $Message"
            Invoke-Expression "$DC exec backend poetry run alembic revision --autogenerate -m `"$Message`""
            Print-Success "Migration created!"
        }
        default {
            Print-Error "Unknown migration action: $Action"
            Write-Host "Available actions: upgrade, downgrade, create"
            exit 1
        }
    }
}

function Rebuild-Dev {
    Print-Info "Rebuilding containers..."
    Invoke-Expression "$DC up -d --build"
    Print-Success "Rebuild completed!"
}

function Clean-Dev {
    Print-Info "Cleaning up development environment..."
    $confirmation = Read-Host "This will remove all containers, volumes, and images. Continue? (y/N)"
    if ($confirmation -eq 'y' -or $confirmation -eq 'Y') {
        Invoke-Expression "$DC down -v --rmi all"
        Print-Success "Cleanup completed!"
    } else {
        Print-Info "Cleanup cancelled."
    }
}

function Show-Status {
    Print-Info "Development environment status:"
    Invoke-Expression "$DC ps"
}

function Install-Package {
    param(
        [string]$Service,
        [string]$Package
    )
    
    if ([string]::IsNullOrEmpty($Service) -or [string]::IsNullOrEmpty($Package)) {
        Print-Error "Usage: .\dev.ps1 install <backend|frontend> <package-name>"
        exit 1
    }
    
    switch ($Service) {
        "backend" {
            Print-Info "Installing Python package: $Package"
            Invoke-Expression "$DC exec backend poetry add $Package"
            Print-Success "Package installed!"
        }
        "frontend" {
            Print-Info "Installing npm package: $Package"
            Invoke-Expression "$DC exec frontend pnpm add $Package"
            Print-Success "Package installed!"
        }
        default {
            Print-Error "Unknown service: $Service"
            Write-Host "Available services: backend, frontend"
            exit 1
        }
    }
}

function Show-Help {
    @"
AutoRPA Studio - Development Helper Script

Usage: .\dev.ps1 <command> [options]

Commands:
  start              Start development environment
  stop               Stop development environment
  restart            Restart development environment
  logs [service]     View logs (all services or specific service)
  shell <service>    Open shell in container (backend, frontend, postgres, redis)
  test <service>     Run tests (backend or frontend)
  migrate <action>   Run database migrations (upgrade, downgrade, create)
  rebuild            Rebuild containers
  clean              Clean up all containers, volumes, and images
  status             Show status of all services
  install <service> <package>  Install package (backend or frontend)
  help               Show this help message

Examples:
  .\dev.ps1 start                    # Start all services
  .\dev.ps1 logs backend             # View backend logs
  .\dev.ps1 shell backend            # Open backend shell
  .\dev.ps1 test backend             # Run backend tests
  .\dev.ps1 migrate upgrade          # Run migrations
  .\dev.ps1 migrate create "add users table"  # Create new migration
  .\dev.ps1 install backend fastapi  # Install Python package
  .\dev.ps1 install frontend axios   # Install npm package

"@
}

# Main script
switch ($Command.ToLower()) {
    "start" {
        Start-Dev
    }
    "stop" {
        Stop-Dev
    }
    "restart" {
        Restart-Dev
    }
    "logs" {
        Show-Logs -Service $Arg1
    }
    "shell" {
        Open-Shell -Service $Arg1
    }
    "test" {
        Run-Tests -Service $Arg1
    }
    "migrate" {
        Run-Migrate -Action $Arg1 -Message $Arg2
    }
    "rebuild" {
        Rebuild-Dev
    }
    "clean" {
        Clean-Dev
    }
    "status" {
        Show-Status
    }
    "install" {
        Install-Package -Service $Arg1 -Package $Arg2
    }
    "help" {
        Show-Help
    }
    default {
        Print-Error "Unknown command: $Command"
        Write-Host ""
        Show-Help
        exit 1
    }
}
