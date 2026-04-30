#!/bin/bash
# AutoRPA Studio - Development Helper Script
# Simplifies common development tasks

set -e

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Docker Compose command
DC="docker-compose -f docker-compose.yml -f docker-compose.dev.yml"

# Helper functions
print_success() {
    echo -e "${GREEN}✓ $1${NC}"
}

print_error() {
    echo -e "${RED}✗ $1${NC}"
}

print_info() {
    echo -e "${YELLOW}ℹ $1${NC}"
}

# Command functions
cmd_start() {
    print_info "Starting development environment..."
    $DC up -d
    print_success "Development environment started!"
    echo ""
    print_info "Services available at:"
    echo "  Frontend:  http://localhost:3000"
    echo "  Backend:   http://localhost:8000"
    echo "  API Docs:  http://localhost:8000/docs"
    echo "  PostgreSQL: localhost:5432"
    echo "  Redis:     localhost:6379"
}

cmd_stop() {
    print_info "Stopping development environment..."
    $DC down
    print_success "Development environment stopped!"
}

cmd_restart() {
    print_info "Restarting development environment..."
    $DC restart
    print_success "Development environment restarted!"
}

cmd_logs() {
    service=${1:-}
    if [ -z "$service" ]; then
        $DC logs -f
    else
        $DC logs -f "$service"
    fi
}

cmd_shell() {
    service=${1:-backend}
    if [ "$service" = "backend" ]; then
        $DC exec backend bash
    elif [ "$service" = "frontend" ]; then
        $DC exec frontend sh
    elif [ "$service" = "postgres" ]; then
        $DC exec postgres psql -U autorpa -d autorpa_db
    elif [ "$service" = "redis" ]; then
        $DC exec redis redis-cli
    else
        print_error "Unknown service: $service"
        echo "Available services: backend, frontend, postgres, redis"
        exit 1
    fi
}

cmd_test() {
    service=${1:-backend}
    if [ "$service" = "backend" ]; then
        print_info "Running backend tests..."
        $DC exec backend poetry run pytest
    elif [ "$service" = "frontend" ]; then
        print_info "Running frontend tests..."
        $DC exec frontend pnpm test
    else
        print_error "Unknown service: $service"
        echo "Available services: backend, frontend"
        exit 1
    fi
}

cmd_migrate() {
    action=${1:-upgrade}
    if [ "$action" = "upgrade" ]; then
        print_info "Running database migrations..."
        $DC exec backend poetry run alembic upgrade head
        print_success "Migrations completed!"
    elif [ "$action" = "downgrade" ]; then
        print_info "Downgrading database..."
        $DC exec backend poetry run alembic downgrade -1
        print_success "Downgrade completed!"
    elif [ "$action" = "create" ]; then
        message=${2:-"migration"}
        print_info "Creating new migration: $message"
        $DC exec backend poetry run alembic revision --autogenerate -m "$message"
        print_success "Migration created!"
    else
        print_error "Unknown migration action: $action"
        echo "Available actions: upgrade, downgrade, create"
        exit 1
    fi
}

cmd_rebuild() {
    print_info "Rebuilding containers..."
    $DC up -d --build
    print_success "Rebuild completed!"
}

cmd_clean() {
    print_info "Cleaning up development environment..."
    read -p "This will remove all containers, volumes, and images. Continue? (y/N) " -n 1 -r
    echo
    if [[ $REPLY =~ ^[Yy]$ ]]; then
        $DC down -v --rmi all
        print_success "Cleanup completed!"
    else
        print_info "Cleanup cancelled."
    fi
}

cmd_status() {
    print_info "Development environment status:"
    $DC ps
}

cmd_install() {
    service=${1:-}
    package=${2:-}
    
    if [ -z "$service" ] || [ -z "$package" ]; then
        print_error "Usage: ./dev.sh install <backend|frontend> <package-name>"
        exit 1
    fi
    
    if [ "$service" = "backend" ]; then
        print_info "Installing Python package: $package"
        $DC exec backend poetry add "$package"
        print_success "Package installed!"
    elif [ "$service" = "frontend" ]; then
        print_info "Installing npm package: $package"
        $DC exec frontend pnpm add "$package"
        print_success "Package installed!"
    else
        print_error "Unknown service: $service"
        echo "Available services: backend, frontend"
        exit 1
    fi
}

cmd_help() {
    cat << EOF
AutoRPA Studio - Development Helper Script

Usage: ./dev.sh <command> [options]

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
  ./dev.sh start                    # Start all services
  ./dev.sh logs backend             # View backend logs
  ./dev.sh shell backend            # Open backend shell
  ./dev.sh test backend             # Run backend tests
  ./dev.sh migrate upgrade          # Run migrations
  ./dev.sh migrate create "add users table"  # Create new migration
  ./dev.sh install backend fastapi  # Install Python package
  ./dev.sh install frontend axios   # Install npm package

EOF
}

# Main script
main() {
    command=${1:-help}
    shift || true
    
    case $command in
        start)
            cmd_start "$@"
            ;;
        stop)
            cmd_stop "$@"
            ;;
        restart)
            cmd_restart "$@"
            ;;
        logs)
            cmd_logs "$@"
            ;;
        shell)
            cmd_shell "$@"
            ;;
        test)
            cmd_test "$@"
            ;;
        migrate)
            cmd_migrate "$@"
            ;;
        rebuild)
            cmd_rebuild "$@"
            ;;
        clean)
            cmd_clean "$@"
            ;;
        status)
            cmd_status "$@"
            ;;
        install)
            cmd_install "$@"
            ;;
        help|--help|-h)
            cmd_help
            ;;
        *)
            print_error "Unknown command: $command"
            echo ""
            cmd_help
            exit 1
            ;;
    esac
}

main "$@"
