# AutoRPA Studio - Development Guide

This guide covers the development environment setup with hot-reload capabilities for rapid development.

## Prerequisites

- Docker Desktop 24.0+ with Docker Compose V2
- Git
- (Optional) VS Code with Docker and Remote Development extensions

## Quick Start

### 1. Clone the Repository

```bash
git clone <repository-url>
cd autorpa-studio
```

### 2. Setup Environment Variables

```bash
# Copy example environment file
cp .env.example .env

# Edit .env with your configuration
# For development, the defaults should work fine
```

### 3. Start Development Environment

```bash
# Start all services with hot-reload enabled
docker-compose -f docker-compose.yml -f docker-compose.dev.yml up

# Or use the shorthand (if you create an alias)
docker-compose -f docker-compose.yml -f docker-compose.dev.yml up -d
```

### 4. Access the Application

- **Frontend**: http://localhost:3000
- **Backend API**: http://localhost:8000
- **API Documentation**: http://localhost:8000/docs
- **PostgreSQL**: localhost:5432
- **Redis**: localhost:6379

## Development Features

### Hot-Reload

Both frontend and backend support hot-reload:

- **Backend**: Changes to Python files in `backend/src/` automatically reload the FastAPI server
- **Frontend**: Changes to TypeScript/React files in `frontend/src/` trigger Next.js hot module replacement

### Source Code Mounting

Your local source code is mounted into the containers:

```yaml
# Backend volumes
- ./backend/src:/app/src:delegated
- ./backend/tests:/app/tests:delegated

# Frontend volumes
- ./frontend/src:/app/src:delegated
- ./frontend/public:/app/public:delegated
```

This means you can edit files on your host machine and see changes immediately in the running containers.

### Debugging Ports

Additional ports are exposed for debugging:

- **Backend Python Debugger (debugpy)**: Port 5678
- **Frontend Node.js Debugger**: Port 9229

#### VS Code Debug Configuration

Create `.vscode/launch.json`:

```json
{
  "version": "0.2.0",
  "configurations": [
    {
      "name": "Python: Remote Attach",
      "type": "python",
      "request": "attach",
      "connect": {
        "host": "localhost",
        "port": 5678
      },
      "pathMappings": [
        {
          "localRoot": "${workspaceFolder}/backend",
          "remoteRoot": "/app"
        }
      ]
    },
    {
      "name": "Node: Attach to Frontend",
      "type": "node",
      "request": "attach",
      "port": 9229,
      "address": "localhost",
      "localRoot": "${workspaceFolder}/frontend",
      "remoteRoot": "/app",
      "protocol": "inspector"
    }
  ]
}
```

## Development Workflow

### Running Database Migrations

```bash
# Run migrations
docker-compose -f docker-compose.yml -f docker-compose.dev.yml exec backend poetry run alembic upgrade head

# Create new migration
docker-compose -f docker-compose.yml -f docker-compose.dev.yml exec backend poetry run alembic revision --autogenerate -m "description"
```

### Running Tests

```bash
# Backend tests
docker-compose -f docker-compose.yml -f docker-compose.dev.yml exec backend poetry run pytest

# Backend tests with coverage
docker-compose -f docker-compose.yml -f docker-compose.dev.yml exec backend poetry run pytest --cov

# Frontend tests
docker-compose -f docker-compose.yml -f docker-compose.dev.yml exec frontend pnpm test

# Frontend tests in watch mode
docker-compose -f docker-compose.yml -f docker-compose.dev.yml exec frontend pnpm test:watch
```

### Installing Dependencies

```bash
# Backend - add new Python package
docker-compose -f docker-compose.yml -f docker-compose.dev.yml exec backend poetry add <package-name>

# Backend - add dev dependency
docker-compose -f docker-compose.yml -f docker-compose.dev.yml exec backend poetry add --group dev <package-name>

# Frontend - add new npm package
docker-compose -f docker-compose.yml -f docker-compose.dev.yml exec frontend pnpm add <package-name>

# Frontend - add dev dependency
docker-compose -f docker-compose.yml -f docker-compose.dev.yml exec frontend pnpm add -D <package-name>
```

### Accessing Container Shells

```bash
# Backend shell
docker-compose -f docker-compose.yml -f docker-compose.dev.yml exec backend bash

# Frontend shell
docker-compose -f docker-compose.yml -f docker-compose.dev.yml exec frontend sh

# PostgreSQL shell
docker-compose -f docker-compose.yml -f docker-compose.dev.yml exec postgres psql -U autorpa -d autorpa_db

# Redis CLI
docker-compose -f docker-compose.yml -f docker-compose.dev.yml exec redis redis-cli
```

### Viewing Logs

```bash
# All services
docker-compose -f docker-compose.yml -f docker-compose.dev.yml logs -f

# Specific service
docker-compose -f docker-compose.yml -f docker-compose.dev.yml logs -f backend
docker-compose -f docker-compose.yml -f docker-compose.dev.yml logs -f frontend

# Last 100 lines
docker-compose -f docker-compose.yml -f docker-compose.dev.yml logs --tail=100 backend
```

## Stopping and Cleaning Up

```bash
# Stop all services
docker-compose -f docker-compose.yml -f docker-compose.dev.yml down

# Stop and remove volumes (WARNING: deletes all data)
docker-compose -f docker-compose.yml -f docker-compose.dev.yml down -v

# Stop and remove images
docker-compose -f docker-compose.yml -f docker-compose.dev.yml down --rmi all
```

## Troubleshooting

### Hot-Reload Not Working

If hot-reload isn't working, try:

1. **Check volume mounts**: Ensure source code is properly mounted
2. **Restart containers**: `docker-compose -f docker-compose.yml -f docker-compose.dev.yml restart`
3. **Rebuild images**: `docker-compose -f docker-compose.yml -f docker-compose.dev.yml up --build`

### Port Already in Use

If you get "port already in use" errors:

```bash
# Check what's using the port
lsof -i :3000  # Frontend
lsof -i :8000  # Backend
lsof -i :5432  # PostgreSQL
lsof -i :6379  # Redis

# Kill the process or change ports in .env
```

### Database Connection Issues

```bash
# Check if PostgreSQL is healthy
docker-compose -f docker-compose.yml -f docker-compose.dev.yml ps postgres

# View PostgreSQL logs
docker-compose -f docker-compose.yml -f docker-compose.dev.yml logs postgres

# Restart PostgreSQL
docker-compose -f docker-compose.yml -f docker-compose.dev.yml restart postgres
```

### Permission Issues (Linux)

If you encounter permission issues with mounted volumes:

```bash
# Fix ownership (run from project root)
sudo chown -R $USER:$USER backend/src frontend/src

# Or run containers with your user ID
export UID=$(id -u)
export GID=$(id -g)
docker-compose -f docker-compose.yml -f docker-compose.dev.yml up
```

## Performance Optimization

### Volume Mount Performance (macOS/Windows)

For better performance on macOS/Windows, the compose file uses `:delegated` consistency mode:

```yaml
volumes:
  - ./backend/src:/app/src:delegated
```

This trades some consistency for better performance. If you need stronger consistency, change to `:cached` or remove the flag.

### Excluding Directories

The compose file excludes certain directories from mounting to improve performance:

```yaml
volumes:
  - /app/node_modules  # Frontend
  - /app/.venv         # Backend
  - /app/__pycache__   # Backend
```

## Development Tips

1. **Use Docker Compose Profiles**: Create profiles for different development scenarios
2. **Enable BuildKit**: Set `DOCKER_BUILDKIT=1` for faster builds
3. **Use .dockerignore**: Ensure `.dockerignore` files exclude unnecessary files
4. **Monitor Resources**: Use `docker stats` to monitor container resource usage
5. **Clean Up Regularly**: Run `docker system prune` to free up disk space

## Next Steps

- Read [ARCHITECTURE.md](./ARCHITECTURE.md) for system design details
- Read [CONTRIBUTING.md](./CONTRIBUTING.md) for contribution guidelines
- Check [backend/README.md](./backend/README.md) for backend-specific docs
- Check [frontend/README.md](./frontend/README.md) for frontend-specific docs

## Support

For issues or questions:
- Check existing GitHub issues
- Create a new issue with detailed description
- Join our Discord community (link TBD)
