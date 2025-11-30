#!/bin/bash
# Docker entrypoint script for Stonks backend
set -e

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

echo -e "${GREEN}Starting Stonks Backend...${NC}"

# Function to wait for a service
wait_for_service() {
    local host=$1
    local port=$2
    local service_name=$3
    local max_attempts=30
    local attempt=1

    echo -e "${YELLOW}Waiting for $service_name at $host:$port...${NC}"
    
    while ! nc -z "$host" "$port" >/dev/null 2>&1; do
        if [ $attempt -eq $max_attempts ]; then
            echo -e "${RED}Failed to connect to $service_name after $max_attempts attempts${NC}"
            exit 1
        fi
        echo "Attempt $attempt/$max_attempts: $service_name not ready yet..."
        sleep 2
        attempt=$((attempt + 1))
    done
    
    echo -e "${GREEN}$service_name is ready!${NC}"
}

# Wait for PostgreSQL
if [ -n "$POSTGRES_HOST" ] && [ -n "$POSTGRES_PORT" ]; then
    wait_for_service "$POSTGRES_HOST" "$POSTGRES_PORT" "PostgreSQL"
fi

# Wait for Redis
if [ -n "$REDIS_HOST" ] && [ -n "$REDIS_PORT" ]; then
    wait_for_service "$REDIS_HOST" "$REDIS_PORT" "Redis"
fi

# Run database migrations (if needed)
if [ "$RUN_MIGRATIONS" = "true" ]; then
    echo -e "${YELLOW}Running database migrations...${NC}"
    alembic upgrade head || {
        echo -e "${RED}Migration failed${NC}"
        exit 1
    }
    echo -e "${GREEN}Migrations completed!${NC}"
fi

# Create necessary directories
mkdir -p /app/results /app/logs /app/results/data_cache

echo -e "${GREEN}Starting application...${NC}"

# Execute the main command
exec "$@"

