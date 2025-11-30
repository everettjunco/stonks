#!/bin/bash
# Health check script for Docker containers

SERVICE_TYPE=${1:-backend}
HOST=${2:-localhost}
PORT=${3:-8000}

case $SERVICE_TYPE in
    backend)
        # Check backend health endpoint
        response=$(curl -s -o /dev/null -w "%{http_code}" http://${HOST}:${PORT}/health)
        if [ "$response" = "200" ]; then
            echo "Backend is healthy"
            exit 0
        else
            echo "Backend health check failed with status: $response"
            exit 1
        fi
        ;;
    
    frontend)
        # Check frontend is responding
        PORT=${3:-8050}
        response=$(curl -s -o /dev/null -w "%{http_code}" http://${HOST}:${PORT})
        if [ "$response" = "200" ]; then
            echo "Frontend is healthy"
            exit 0
        else
            echo "Frontend health check failed with status: $response"
            exit 1
        fi
        ;;
    
    postgres)
        # Check PostgreSQL
        if command -v pg_isready > /dev/null; then
            pg_isready -h ${HOST} -p ${PORT:-5432}
            exit $?
        else
            echo "pg_isready not available"
            exit 1
        fi
        ;;
    
    redis)
        # Check Redis
        if command -v redis-cli > /dev/null; then
            redis-cli -h ${HOST} -p ${PORT:-6379} ping > /dev/null 2>&1
            exit $?
        else
            echo "redis-cli not available"
            exit 1
        fi
        ;;
    
    *)
        echo "Unknown service type: $SERVICE_TYPE"
        exit 1
        ;;
esac

