#!/bin/bash
# AutoRPA Studio - Quick Start Script
# This script helps you get started with AutoRPA Studio using Docker Compose

set -e

echo "🚀 AutoRPA Studio - Quick Start"
echo "================================"
echo ""

# Check if Docker is installed
if ! command -v docker &> /dev/null; then
    echo "❌ Error: Docker is not installed"
    echo "Please install Docker from https://docs.docker.com/get-docker/"
    exit 1
fi

# Check if Docker Compose is available
if ! docker compose version &> /dev/null; then
    echo "❌ Error: Docker Compose is not available"
    echo "Please install Docker Compose v2 or update Docker Desktop"
    exit 1
fi

# Check if .env file exists
if [ ! -f .env ]; then
    echo "📝 Creating .env file from .env.example..."
    cp .env.example .env
    echo "✅ .env file created"
    echo ""
    echo "⚠️  IMPORTANT: Please edit .env and configure:"
    echo "   - JWT_SECRET (generate a strong secret key)"
    echo "   - POSTGRES_PASSWORD (set a secure password)"
    echo "   - LLM_API_KEY (if using AI features)"
    echo ""
    read -p "Press Enter to continue after editing .env, or Ctrl+C to exit..."
fi

echo "🔨 Building Docker images..."
docker compose build

echo ""
echo "🚀 Starting services..."
docker compose up -d

echo ""
echo "⏳ Waiting for services to be healthy..."
echo "   This may take a few minutes on first run..."

# Wait for services to be healthy
max_attempts=60
attempt=0

while [ $attempt -lt $max_attempts ]; do
    if docker compose ps | grep -q "healthy"; then
        healthy_count=$(docker compose ps | grep -c "healthy" || true)
        total_services=4
        
        echo "   Services healthy: $healthy_count/$total_services"
        
        if [ "$healthy_count" -eq "$total_services" ]; then
            echo ""
            echo "✅ All services are healthy!"
            break
        fi
    fi
    
    attempt=$((attempt + 1))
    sleep 5
done

if [ $attempt -eq $max_attempts ]; then
    echo ""
    echo "⚠️  Warning: Services took longer than expected to start"
    echo "   Check logs with: docker compose logs"
fi

echo ""
echo "🎉 AutoRPA Studio is ready!"
echo "================================"
echo ""
echo "📱 Access the application:"
echo "   Frontend:  http://localhost:3000"
echo "   Backend:   http://localhost:8000"
echo "   API Docs:  http://localhost:8000/docs"
echo ""
echo "📊 Useful commands:"
echo "   View logs:        docker compose logs -f"
echo "   Stop services:    docker compose stop"
echo "   Restart services: docker compose restart"
echo "   Remove all:       docker compose down -v"
echo ""
echo "📖 For more information, see README.md"
