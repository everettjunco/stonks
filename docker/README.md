# Docker Deployment

This directory contains Docker-related configuration files for the Stonks application.

## Directory Structure

```
docker/
├── nginx/
│   └── nginx.conf          # Nginx reverse proxy configuration
├── README.md               # This file
└── (future additions)
    ├── prometheus/         # Prometheus configuration
    ├── grafana/           # Grafana dashboards
    └── scripts/           # Additional deployment scripts
```

## Quick Start

From the project root:

```bash
# Start all services
docker-compose up -d

# View logs
docker-compose logs -f

# Stop services
docker-compose down
```

## Nginx Configuration

The `nginx/nginx.conf` file provides:
- Reverse proxy for backend API and frontend
- WebSocket support for real-time features
- Gzip compression
- Rate limiting
- SSL/TLS configuration (template)
- Security headers

### Usage

Nginx is configured as an optional service in `docker-compose.yml` with the `production` profile:

```bash
# Start with Nginx
docker-compose --profile production up -d

# Without Nginx (direct access)
docker-compose up -d
```

### Customization

Edit `nginx/nginx.conf` to:
- Change rate limits
- Configure SSL certificates
- Add custom headers
- Adjust upstream servers

## Environment Variables

All services use environment variables from `.env` file. See `env.template` for all options.

Key variables:
- `BACKEND_API_URL`: Backend URL for frontend
- `POSTGRES_PASSWORD`: Database password
- `API_KEY`: API authentication key
- `ENVIRONMENT`: development, staging, or production

## Multi-Stage Builds

Our Dockerfiles use multi-stage builds:

### Backend (Dockerfile.backend)
- **base**: System dependencies
- **dependencies**: Python packages
- **production**: Minimal runtime
- **development**: Dev tools + hot reload

### Frontend (Dockerfile.frontend)
- **base**: System dependencies
- **dependencies**: Python packages
- **production**: Minimal runtime
- **development**: Dev tools + hot reload

Target selection:

```bash
# Production build
docker-compose build

# Development build
docker-compose -f docker-compose.yml -f docker-compose.dev.yml build
```

## Health Checks

All containers have health checks:
- **Backend**: `curl http://localhost:8000/health`
- **Frontend**: `curl http://localhost:8050`
- **PostgreSQL**: `pg_isready`
- **Redis**: `redis-cli ping`

Check health status:

```bash
docker-compose ps
# or
docker inspect --format='{{.State.Health.Status}}' stonks-backend
```

## Volumes

Named volumes for persistence:
- `postgres_data`: PostgreSQL database
- `redis_data`: Redis persistence

Local mounts (development):
- `./results`: Application results
- `./logs`: Application logs
- `./config`: Configuration files

## Networks

All services communicate via the `stonks-network` bridge network.

View network:

```bash
docker network inspect stonks_stonks-network
```

## Security

Security features:
- ✅ Non-root users in containers
- ✅ Read-only config mounts
- ✅ Network isolation
- ✅ Health checks
- ✅ Resource limits (configure in compose file)
- ✅ Secrets via environment variables

For production:
- Use Docker secrets or AWS Secrets Manager
- Enable TLS/SSL
- Restrict network access
- Regular security updates

## Troubleshooting

### Container won't start

```bash
# Check logs
docker-compose logs backend

# Check health
docker-compose ps
```

### Database connection issues

```bash
# Ensure PostgreSQL is ready
docker-compose exec postgres pg_isready -U stonks

# Check connection string
docker-compose exec backend env | grep DATABASE_URL
```

### Port conflicts

```bash
# Change ports in .env
BACKEND_PORT=8001
FRONTEND_PORT=8051
```

### Clear everything and restart

```bash
docker-compose down -v  # WARNING: Deletes data volumes
docker-compose up -d
```

## Additional Resources

- [Docker Compose Documentation](https://docs.docker.com/compose/)
- [Dockerfile Best Practices](https://docs.docker.com/develop/develop-images/dockerfile_best-practices/)
- [Main Deployment Guide](../DEPLOYMENT_GUIDE.md)

