#!/bin/bash
# AutoRPA Studio - Docker Environment Test Script
# Task 5.5: Test complete Docker environment
# Requirements: 16.3, 16.4, 16.5, 16.10

# Colors
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
CYAN='\033[0;36m'
NC='\033[0m' # No Color

echo -e "${CYAN}========================================${NC}"
echo -e "${CYAN}AutoRPA Studio - Docker Environment Test${NC}"
echo -e "${CYAN}========================================${NC}"
echo ""

# Check if Docker is available
echo -e "${YELLOW}[1/8] Checking Docker availability...${NC}"
if command -v docker &> /dev/null; then
    DOCKER_VERSION=$(docker --version)
    echo -e "${GREEN}✓ Docker is available: $DOCKER_VERSION${NC}"
else
    echo -e "${RED}✗ Docker is not available. Please install Docker.${NC}"
    echo -e "${YELLOW}  Download from: https://www.docker.com/products/docker-desktop${NC}"
    exit 1
fi

# Check if .env file exists
echo ""
echo -e "${YELLOW}[2/8] Checking .env file...${NC}"
if [ -f ".env" ]; then
    echo -e "${GREEN}✓ .env file exists${NC}"
else
    echo -e "${YELLOW}✗ .env file not found. Creating from .env.example...${NC}"
    cp .env.example .env
    echo -e "${GREEN}✓ .env file created. Please review and update if needed.${NC}"
fi

# Stop any existing containers
echo ""
echo -e "${YELLOW}[3/8] Stopping existing containers...${NC}"
docker compose down 2>/dev/null
echo -e "${GREEN}✓ Existing containers stopped${NC}"

# Build and start services
echo ""
echo -e "${YELLOW}[4/8] Building and starting Docker services...${NC}"
echo -e "${CYAN}  This may take several minutes on first run...${NC}"
if docker compose up -d --build; then
    echo -e "${GREEN}✓ All services started successfully${NC}"
else
    echo -e "${RED}✗ Failed to start services${NC}"
    exit 1
fi

# Wait for services to be healthy
echo ""
echo -e "${YELLOW}[5/8] Waiting for services to be healthy...${NC}"
echo -e "${CYAN}  Waiting 30 seconds for services to initialize...${NC}"
sleep 30

# Check service status
echo ""
echo -e "${YELLOW}[6/8] Checking service status...${NC}"
docker compose ps --format "table {{.Service}}\t{{.State}}\t{{.Status}}"

# Test frontend accessibility
echo ""
echo -e "${YELLOW}[7/8] Testing service endpoints...${NC}"

echo -e "${CYAN}  Testing frontend at http://localhost:3000...${NC}"
if curl -f -s -o /dev/null -w "%{http_code}" http://localhost:3000 | grep -q "200"; then
    echo -e "${GREEN}  ✓ Frontend is accessible${NC}"
else
    echo -e "${RED}  ✗ Frontend is not accessible${NC}"
fi

echo -e "${CYAN}  Testing frontend health endpoint...${NC}"
FRONTEND_HEALTH=$(curl -s http://localhost:3000/api/health)
if [ $? -eq 0 ]; then
    echo -e "${GREEN}  ✓ Frontend health check passed${NC}"
    echo -e "    Status: $(echo $FRONTEND_HEALTH | jq -r '.status' 2>/dev/null || echo 'N/A')"
else
    echo -e "${RED}  ✗ Frontend health check failed${NC}"
fi

echo -e "${CYAN}  Testing backend at http://localhost:8000...${NC}"
if curl -f -s -o /dev/null -w "%{http_code}" http://localhost:8000 | grep -q "200"; then
    echo -e "${GREEN}  ✓ Backend is accessible${NC}"
else
    echo -e "${RED}  ✗ Backend is not accessible${NC}"
fi

echo -e "${CYAN}  Testing backend health endpoint...${NC}"
BACKEND_HEALTH=$(curl -s http://localhost:8000/health)
if [ $? -eq 0 ]; then
    echo -e "${GREEN}  ✓ Backend health check passed${NC}"
    echo -e "    Status: $(echo $BACKEND_HEALTH | jq -r '.status' 2>/dev/null || echo 'N/A')"
    echo -e "    Database: $(echo $BACKEND_HEALTH | jq -r '.database' 2>/dev/null || echo 'N/A')"
    echo -e "    Redis: $(echo $BACKEND_HEALTH | jq -r '.redis' 2>/dev/null || echo 'N/A')"
else
    echo -e "${RED}  ✗ Backend health check failed${NC}"
fi

echo -e "${CYAN}  Testing backend API docs at http://localhost:8000/docs...${NC}"
if curl -f -s -o /dev/null -w "%{http_code}" http://localhost:8000/docs | grep -q "200"; then
    echo -e "${GREEN}  ✓ API documentation is accessible${NC}"
else
    echo -e "${RED}  ✗ API documentation is not accessible${NC}"
fi

# Display container logs summary
echo ""
echo -e "${YELLOW}[8/8] Container logs summary...${NC}"
echo -e "${CYAN}  Recent logs from each service:${NC}"
echo ""
echo -e "${CYAN}  --- Backend Logs ---${NC}"
docker compose logs --tail=10 backend
echo ""
echo -e "${CYAN}  --- Frontend Logs ---${NC}"
docker compose logs --tail=10 frontend
echo ""
echo -e "${CYAN}  --- PostgreSQL Logs ---${NC}"
docker compose logs --tail=10 postgres
echo ""
echo -e "${CYAN}  --- Redis Logs ---${NC}"
docker compose logs --tail=10 redis

# Summary
echo ""
echo -e "${CYAN}========================================${NC}"
echo -e "${CYAN}Test Summary${NC}"
echo -e "${CYAN}========================================${NC}"
echo ""
echo -e "${YELLOW}Services Status:${NC}"
docker compose ps

echo ""
echo -e "${YELLOW}Next Steps:${NC}"
echo -e "${CYAN}  1. Access frontend at: http://localhost:3000${NC}"
echo -e "${CYAN}  2. Access backend at: http://localhost:8000${NC}"
echo -e "${CYAN}  3. Access API docs at: http://localhost:8000/docs${NC}"
echo -e "${CYAN}  4. View logs: docker compose logs -f [service-name]${NC}"
echo -e "${CYAN}  5. Stop services: docker compose down${NC}"
echo ""
echo -e "${CYAN}========================================${NC}"
