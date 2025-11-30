# Stonks Deployment Guide

Complete guide for deploying the Stonks ML Stock Prediction Platform in various environments.

## 📋 Table of Contents

1. [Overview](#overview)
2. [Deployment Options](#deployment-options)
3. [Quick Start](#quick-start)
4. [Local Development](#local-development)
5. [Production Deployment](#production-deployment)
6. [Environment Configuration](#environment-configuration)
7. [Security Best Practices](#security-best-practices)
8. [Monitoring & Maintenance](#monitoring--maintenance)
9. [Troubleshooting](#troubleshooting)
10. [FAQ](#faq)

---

## Overview

Stonks is a full-stack ML platform consisting of:
- **Backend API:** FastAPI with ML pipelines, Celery workers
- **Frontend:** Dash web application
- **Database:** PostgreSQL for data persistence
- **Cache/Queue:** Redis for caching and Celery task queue

### Architecture

```
┌─────────────┐     ┌─────────────┐     ┌──────────────┐
│   Frontend  │────▶│   Backend   │────▶│  PostgreSQL  │
│  (Dash:8050)│     │(FastAPI:8000)│     │   Database   │
└─────────────┘     └─────────────┘     └──────────────┘
                           │
                           ▼
                    ┌─────────────┐
                    │    Redis    │
                    │  (Cache +   │
                    │   Celery)   │
                    └─────────────┘
                           │
                           ▼
                    ┌─────────────┐
                    │   Celery    │
                    │   Workers   │
                    └─────────────┘
```

---

## Deployment Options

| Option | Use Case | Complexity | Cost | Scalability |
|--------|----------|------------|------|-------------|
| **Local (Docker Compose)** | Development, testing | ⭐ Low | Free | Limited |
| **Local (Native)** | Development on bare metal | ⭐⭐ Medium | Free | Limited |
| **AWS EC2 (Monolith)** | Small to medium production | ⭐⭐ Medium | $135-175/mo | Manual |
| **AWS ECS/Fargate** | Production with auto-scaling | ⭐⭐⭐ High | $270+/mo | Automatic |

---

## Quick Start

### Prerequisites

- Docker & Docker Compose installed
- Git installed
- 8GB+ RAM available

### 5-Minute Setup

```bash
# 1. Clone repository
git clone https://github.com/your-org/stonks.git
cd stonks

# 2. Configure environment
cp env.template .env
# Edit .env with your settings (or use defaults for development)

# 3. Start all services
make docker-up

# 4. Wait for services to be ready (~30 seconds)
make health-check

# 5. Access the application
# Frontend: http://localhost:8050
# Backend API: http://localhost:8000/docs
# Prometheus Metrics: http://localhost:8000/metrics
```

That's it! 🎉

---

## Local Development

### Using Docker Compose (Recommended)

**Start Development Environment:**

```bash
# Build and start with hot-reload
make docker-up-dev

# Or manually:
docker-compose -f docker-compose.yml -f docker-compose.dev.yml up
```

**Development Features:**
- ✅ Hot reload for code changes
- ✅ Debug mode enabled
- ✅ Verbose logging
- ✅ Source code mounted as volumes

**Common Commands:**

```bash
# View logs
make docker-logs

# Run tests
make docker-test

# Access backend shell
make docker-shell-backend

# Run database migrations
make migrate

# Stop all services
make docker-down
```

### Native Installation (Without Docker)

**System Requirements:**
- Python 3.13+
- PostgreSQL 16+
- Redis 7+

**Setup:**

```bash
# 1. Install system dependencies (Ubuntu/Debian)
sudo apt-get update
sudo apt-get install -y python3.13 python3.13-venv postgresql redis-server

# 2. Create virtual environment
python3.13 -m venv venv
source venv/bin/activate

# 3. Install Python dependencies
pip install -r requirements.txt
pip install -r frontend/requirements.txt

# 4. Configure PostgreSQL
sudo -u postgres psql
CREATE DATABASE stonks;
CREATE USER stonks WITH PASSWORD 'your-password';
GRANT ALL PRIVILEGES ON DATABASE stonks TO stonks;
\q

# 5. Configure environment
cp env.template .env
# Edit .env with local configuration

# 6. Run migrations
alembic upgrade head

# 7. Start services (separate terminals)
# Terminal 1: Backend
uvicorn server:app --reload

# Terminal 2: Frontend
python -m frontend.app

# Terminal 3: Celery Worker
celery -A celery_app worker --loglevel=INFO
```

---

## Production Deployment

### Option 1: AWS EC2 (Monolith)

**Best for:** Small to medium production deployments, predictable workloads

**See:** [AWS EC2 Deployment Guide](docs/AWS_EC2_DEPLOYMENT.md)

**Summary:**
1. Launch EC2 instance (t3.xlarge recommended)
2. Install Docker or native dependencies
3. Clone repository and configure
4. Setup SSL with Let's Encrypt
5. Configure systemd services
6. Setup monitoring and backups

**Estimated Cost:** $135-175/month

### Option 2: AWS ECS/Fargate (Containerized)

**Best for:** Production with auto-scaling, high availability

**See:** [AWS ECS Deployment Guide](docs/AWS_ECS_DEPLOYMENT.md)

**Summary:**
1. Push images to ECR
2. Create VPC and networking
3. Setup RDS and ElastiCache
4. Create ECS cluster and services
5. Configure Application Load Balancer
6. Enable auto-scaling

**Estimated Cost:** $270+/month (scales with usage)

### Option 3: Docker Compose on VPS

**Best for:** Budget deployments, simple production

```bash
# On your VPS (DigitalOcean, Linode, etc.)
git clone https://github.com/your-org/stonks.git
cd stonks

# Configure for production
cp env.template .env
nano .env  # Set ENVIRONMENT=production, secure passwords, etc.

# Build and start
BUILD_TARGET=production docker-compose up -d

# Setup Nginx reverse proxy (recommended)
sudo apt-get install nginx
sudo cp docker/nginx/nginx.conf /etc/nginx/sites-available/stonks
# Configure and enable
```

---

## Environment Configuration

### Required Variables

```bash
# Security (REQUIRED - Generate secure values)
API_KEY=<generate-with-openssl-rand-hex-32>
SECRET_KEY=<generate-with-openssl-rand-hex-32>

# Database
POSTGRES_PASSWORD=<secure-password>
DATABASE_URL=postgresql://stonks:password@postgres:5432/stonks

# Redis
REDIS_URL=redis://redis:6379/0

# Environment
ENVIRONMENT=production  # or development, staging
```

### Optional Variables

```bash
# Logging
LOG_LEVEL=INFO  # DEBUG, INFO, WARNING, ERROR, CRITICAL

# Performance
UVICORN_WORKERS=4  # (2 x CPU cores) + 1
CELERY_WORKERS=4

# Frontend
DASH_DEBUG=False  # Always False in production
BACKEND_API_URL=http://backend:8000

# Features
ENABLE_METRICS=true
ENABLE_RATE_LIMITING=true
```

### Generating Secure Keys

```bash
# API Key
openssl rand -hex 32

# Secret Key
openssl rand -hex 32

# Database Password
openssl rand -base64 24
```

---

## Security Best Practices

### 🔐 Authentication & Secrets

- ✅ Never commit `.env` files
- ✅ Use strong, unique passwords (24+ characters)
- ✅ Rotate API keys regularly
- ✅ Use AWS Secrets Manager or similar in production
- ✅ Enable encryption at rest for databases

### 🛡️ Network Security

- ✅ Use HTTPS/TLS in production (Let's Encrypt)
- ✅ Configure firewall (ufw, security groups)
- ✅ Restrict SSH access by IP
- ✅ Use VPC with private subnets (AWS)
- ✅ Enable security groups (AWS)

### 🔒 Container Security

- ✅ Run containers as non-root user (already configured)
- ✅ Enable image scanning in ECR
- ✅ Use minimal base images
- ✅ Regular security updates
- ✅ Limit container resources

### 📝 Access Control

- ✅ Use IAM roles instead of access keys (AWS)
- ✅ Principle of least privilege
- ✅ Enable audit logging
- ✅ Regular security audits

### Checklist

```bash
# Production Security Checklist
- [ ] Changed all default passwords
- [ ] Generated secure API keys
- [ ] Enabled HTTPS/SSL
- [ ] Configured firewall rules
- [ ] Restricted database access
- [ ] Enabled backup automation
- [ ] Setup monitoring/alerting
- [ ] Configured logging
- [ ] Reviewed security group rules
- [ ] Updated all dependencies
```

---

## Monitoring & Maintenance

### Health Checks

```bash
# Manual health check
curl http://localhost:8000/health

# Using Makefile
make health-check

# Expected response
{"status": "healthy", "database": "connected", "redis": "connected"}
```

### Metrics

**Prometheus Metrics:** `http://localhost:8000/metrics/prometheus`

**Key Metrics:**
- `http_requests_total` - Total HTTP requests
- `http_request_duration_seconds` - Request latency
- `celery_task_total` - Celery task count
- `database_connections` - Active DB connections

### Logging

**Docker Logs:**
```bash
# All services
docker-compose logs -f

# Specific service
docker-compose logs -f backend
docker-compose logs -f frontend

# Last 100 lines
docker-compose logs --tail=100 backend
```

**Native Logs:**
```bash
# Systemd services
sudo journalctl -u stonks-backend -f
sudo journalctl -u stonks-frontend -f

# Application logs
tail -f logs/app.log
```

### Backups

**Database Backup Script:**

```bash
#!/bin/bash
# backup-db.sh
TIMESTAMP=$(date +%Y%m%d_%H%M%S)
BACKUP_DIR="/var/backups/stonks"

mkdir -p $BACKUP_DIR

# Backup PostgreSQL
docker-compose exec -T postgres pg_dump -U stonks stonks | \
    gzip > $BACKUP_DIR/db_$TIMESTAMP.sql.gz

# Cleanup old backups (keep 7 days)
find $BACKUP_DIR -name "db_*.sql.gz" -mtime +7 -delete
```

**Automated Backups (cron):**

```bash
# Run daily at 2 AM
0 2 * * * /usr/local/bin/backup-db.sh
```

### Updates

**Update Docker Images:**

```bash
# Pull latest images
docker-compose pull

# Restart with new images
docker-compose up -d

# Or use zero-downtime update
docker-compose up -d --no-deps --build backend
```

**Update Dependencies:**

```bash
# Update requirements
pip install --upgrade -r requirements.txt

# Test before deploying
make test
```

---

## Troubleshooting

### Services Won't Start

**Check logs:**
```bash
docker-compose logs backend
docker-compose logs postgres
```

**Common issues:**
- Port already in use: Change ports in `.env`
- Database not ready: Wait 30 seconds and retry
- Permission errors: Check file ownership

### Database Connection Failed

```bash
# Check PostgreSQL is running
docker-compose ps postgres

# Check connection string
echo $DATABASE_URL

# Test connection
docker-compose exec postgres psql -U stonks -d stonks -c "SELECT 1;"
```

### Frontend Can't Reach Backend

```bash
# Check backend is accessible
curl http://localhost:8000/health

# Check BACKEND_API_URL in frontend
docker-compose exec frontend env | grep BACKEND_API_URL

# Check Docker network
docker network inspect stonks_stonks-network
```

### High Memory Usage

```bash
# Check memory usage
docker stats

# Reduce workers
# In .env:
UVICORN_WORKERS=2
CELERY_WORKERS=2

# Restart
docker-compose restart
```

### Performance Issues

**Optimize PostgreSQL:**
```sql
-- Increase shared_buffers (25% of RAM)
ALTER SYSTEM SET shared_buffers = '2GB';
ALTER SYSTEM SET effective_cache_size = '6GB';
```

**Optimize Redis:**
```bash
# Increase maxmemory
docker-compose exec redis redis-cli CONFIG SET maxmemory 2gb
docker-compose exec redis redis-cli CONFIG SET maxmemory-policy allkeys-lru
```

---

## FAQ

### Q: Can I run this on Raspberry Pi?

A: Technically yes, but not recommended. Minimum 4GB RAM, expect slow training. Use `arm64` Docker images.

### Q: How do I scale horizontally?

A: Use AWS ECS with auto-scaling (see [AWS_ECS_DEPLOYMENT.md](docs/AWS_ECS_DEPLOYMENT.md)) or Kubernetes.

### Q: What about HTTPS?

A: Use Nginx with Let's Encrypt (EC2) or AWS Certificate Manager (ALB).

### Q: Can I use MySQL instead of PostgreSQL?

A: Not recommended. Code is optimized for PostgreSQL features. SQLite works for development.

### Q: How do I enable GPU support?

A: Install `nvidia-docker2`, update `docker-compose.yml` to use GPU runtime. See TensorFlow GPU docs.

### Q: What's the minimum server spec?

- **Development:** 4GB RAM, 2 CPU cores
- **Production:** 8GB RAM, 4 CPU cores
- **Recommended:** 16GB RAM, 8 CPU cores

### Q: How do I migrate from EC2 to ECS?

1. Build and push Docker images to ECR
2. Export PostgreSQL database
3. Setup RDS and import data
4. Deploy ECS services
5. Switch DNS to ALB
6. Terminate EC2 instance

---

## Additional Resources

- **[AWS EC2 Deployment Guide](docs/AWS_EC2_DEPLOYMENT.md)** - Detailed EC2 setup
- **[AWS ECS Deployment Guide](docs/AWS_ECS_DEPLOYMENT.md)** - Containerized deployment
- **[Development Guide](DEVELOPMENT.md)** - Contributing and development setup
- **[API Documentation](http://localhost:8000/docs)** - Interactive API docs
- **[Frontend README](frontend/README.md)** - Frontend-specific docs

---

## Support

- **Issues:** GitHub Issues
- **Documentation:** This guide + inline code docs
- **Logs:** Check application logs first
- **Community:** TBD

---

## License

See [LICENSE](LICENSE) file.

---

**Last Updated:** November 30, 2025  
**Version:** 1.0.0  
**Sprint:** 16

