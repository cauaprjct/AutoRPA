#!/bin/bash
# AutoRPA Studio - Test Database Management Script
# Provides convenient commands for managing the test database
# Requirements: 18.3

set -e

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Script directory
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$(cd "$SCRIPT_DIR/../.." && pwd)"

# Change to project root
cd "$PROJECT_ROOT"

# Function to print colored messages
print_info() {
    echo -e "${GREEN}[INFO]${NC} $1"
}

print_warning() {
    echo -e "${YELLOW}[WARN]${NC} $1"
}

print_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

# Function to check if test database is running
is_running() {
    docker-compose -f docker-compose.test.yml ps | grep -q "postgres-test.*Up"
}

# Function to check if test database is healthy
is_healthy() {
    docker-compose -f docker-compose.test.yml ps | grep -q "postgres-test.*healthy"
}

# Start test database
start() {
    print_info "Starting test database..."
    
    if is_running; then
        print_warning "Test database is already running"
        return 0
    fi
    
    docker-compose -f docker-compose.test.yml up -d
    
    print_info "Waiting for test database to be healthy..."
    local max_attempts=30
    local attempt=0
    
    while [ $attempt -lt $max_attempts ]; do
        if is_healthy; then
            print_info "Test database is ready!"
            return 0
        fi
        
        attempt=$((attempt + 1))
        echo -n "."
        sleep 1
    done
    
    echo ""
    print_error "Test database failed to become healthy after ${max_attempts} seconds"
    print_info "Check logs with: docker-compose -f docker-compose.test.yml logs postgres-test"
    return 1
}

# Stop test database
stop() {
    print_info "Stopping test database..."
    docker-compose -f docker-compose.test.yml stop
    print_info "Test database stopped"
}

# Stop and remove test database (with volumes)
down() {
    print_info "Stopping and removing test database..."
    docker-compose -f docker-compose.test.yml down -v
    print_info "Test database removed (all data cleared)"
}

# Restart test database
restart() {
    print_info "Restarting test database..."
    stop
    start
}

# Show test database status
status() {
    print_info "Test database status:"
    docker-compose -f docker-compose.test.yml ps
}

# Show test database logs
logs() {
    print_info "Test database logs:"
    docker-compose -f docker-compose.test.yml logs postgres-test
}

# Follow test database logs
logs_follow() {
    print_info "Following test database logs (Ctrl+C to stop):"
    docker-compose -f docker-compose.test.yml logs -f postgres-test
}

# Connect to test database with psql
connect() {
    print_info "Connecting to test database..."
    
    if ! is_running; then
        print_error "Test database is not running. Start it with: $0 start"
        return 1
    fi
    
    docker exec -it autorpa-postgres-test psql -U autorpa -d autorpa_test
}

# Reset test database (stop, remove, start)
reset() {
    print_info "Resetting test database..."
    down
    start
}

# Run tests with test database
test() {
    print_info "Running tests..."
    
    # Start test database if not running
    if ! is_running; then
        print_info "Test database not running, starting it..."
        start || return 1
    fi
    
    # Wait for database to be healthy
    if ! is_healthy; then
        print_info "Waiting for test database to be healthy..."
        local max_attempts=30
        local attempt=0
        
        while [ $attempt -lt $max_attempts ]; do
            if is_healthy; then
                break
            fi
            
            attempt=$((attempt + 1))
            sleep 1
        done
        
        if ! is_healthy; then
            print_error "Test database is not healthy"
            return 1
        fi
    fi
    
    # Run tests
    cd backend
    print_info "Running pytest..."
    pytest "$@"
}

# Show help
help() {
    cat << EOF
AutoRPA Studio - Test Database Management Script

Usage: $0 <command> [options]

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
    $0 start

    # Run all tests
    $0 test

    # Run specific test file
    $0 test tests/integration/test_auth_endpoints.py

    # Run tests with coverage
    $0 test --cov=src --cov-report=html

    # Run only unit tests
    $0 test -m unit

    # Connect to test database
    $0 connect

    # Reset test database (clean slate)
    $0 reset

    # Stop and cleanup
    $0 down

Environment Variables:
    TEST_POSTGRES_USER      Test database user (default: autorpa)
    TEST_POSTGRES_PASSWORD  Test database password (default: autorpa_test_password)
    TEST_POSTGRES_DB        Test database name (default: autorpa_test)
    TEST_POSTGRES_PORT      Test database port (default: 5433)

Requirements: 18.3
EOF
}

# Main command dispatcher
case "${1:-help}" in
    start)
        start
        ;;
    stop)
        stop
        ;;
    down)
        down
        ;;
    restart)
        restart
        ;;
    reset)
        reset
        ;;
    status)
        status
        ;;
    logs)
        logs
        ;;
    logs-follow)
        logs_follow
        ;;
    connect)
        connect
        ;;
    test)
        shift
        test "$@"
        ;;
    help|--help|-h)
        help
        ;;
    *)
        print_error "Unknown command: $1"
        echo ""
        help
        exit 1
        ;;
esac

