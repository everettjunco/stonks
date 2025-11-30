# Stonks Quick Reference Card

## 🚀 Getting Started

```bash
# Clone and start (5 minutes)
git clone <repo> && cd stonks
cp env.template .env
make docker-up

# Access
open http://localhost:8050        # Frontend
open http://localhost:8000/docs   # Backend API
```

## 📋 Essential Commands

### Development
```bash
make docker-up-dev      # Start with hot-reload
make docker-logs        # View all logs
make docker-logs-backend # Backend logs only
make docker-shell-backend # Shell access
make docker-test        # Run tests
make health-check       # Check all services
```

### Database
```bash
make migrate            # Run migrations
make migrate-create name=description  # Create migration
make db-shell           # PostgreSQL shell
```

### Production
```bash
make docker-build-prod  # Build production images
make deploy-local       # Deploy locally
make aws-push          # Push to AWS ECR
./scripts/deploy-ecs.sh # Deploy to ECS
```

### Cleanup
```bash
make docker-down        # Stop services
make docker-down-volumes # Stop + delete data
make clean              # Clean temp files
```

## 🔧 Docker Compose

```bash
# Start services
docker-compose up -d

# Stop services
docker-compose down

# View logs
docker-compose logs -f [service]

# Restart service
docker-compose restart backend

# Rebuild and restart
docker-compose up -d --build backend

# Check status
docker-compose ps
```

## 🏥 Health Checks

```bash
# Backend
curl http://localhost:8000/health

# Frontend
curl http://localhost:8050

# PostgreSQL
docker-compose exec postgres pg_isready

# Redis
docker-compose exec redis redis-cli ping

# All services
make health-check
```

## 📊 Monitoring

```bash
# Prometheus metrics
curl http://localhost:8000/metrics/prometheus

# Container stats
docker stats

# Container health
docker inspect stonks-backend --format='{{.State.Health.Status}}'
```

## 🐛 Troubleshooting

### Port Conflicts
```bash
# Change ports in .env
BACKEND_PORT=8001
FRONTEND_PORT=8051
```

### Database Connection Issues
```bash
# Check PostgreSQL
docker-compose ps postgres
docker-compose logs postgres

# Check connection string
echo $DATABASE_URL
```

### Reset Everything
```bash
docker-compose down -v  # ⚠️  Deletes all data
docker-compose up -d
```

### View Container Logs
```bash
docker-compose logs -f --tail=100 backend
```

## ☁️ AWS Deployment

### ECR Login
```bash
aws ecr get-login-password --region us-east-1 | \
  docker login --username AWS --password-stdin \
  <account-id>.dkr.ecr.us-east-1.amazonaws.com
```

### Push Images
```bash
make aws-ecr-login
make aws-push
```

### Deploy to ECS
```bash
./scripts/deploy-ecs.sh
```

## 📁 Important Files

| File | Purpose |
|------|---------|
| `.env` | Environment configuration |
| `docker-compose.yml` | Service orchestration |
| `Makefile` | Command shortcuts |
| `DEPLOYMENT_GUIDE.md` | Master deployment guide |
| `docs/AWS_EC2_DEPLOYMENT.md` | EC2 deployment |
| `docs/AWS_ECS_DEPLOYMENT.md` | ECS deployment |

## 🔐 Security

```bash
# Generate secure keys
openssl rand -hex 32  # API_KEY
openssl rand -hex 32  # SECRET_KEY
openssl rand -base64 24  # Passwords
```

## 📈 Performance

```bash
# Scale Celery workers
docker-compose up -d --scale celery-worker=4

# Increase Uvicorn workers (in .env)
UVICORN_WORKERS=8
```

## 🌐 URLs (Local)

- Frontend: http://localhost:8050
- Backend API: http://localhost:8000/docs
- Health Check: http://localhost:8000/health
- Metrics: http://localhost:8000/metrics/prometheus
- PostgreSQL: localhost:5432
- Redis: localhost:6379

## 💡 Tips

### Development Workflow
1. Make code changes
2. Hot-reload automatically picks up changes
3. Check logs: `make docker-logs`
4. Run tests: `make docker-test`

### Production Deployment
1. Update `.env` with production values
2. Build: `make docker-build-prod`
3. Test locally: `make deploy-local`
4. Deploy to cloud: Follow deployment guides

### Debugging
1. Check logs: `make docker-logs-backend`
2. Check health: `make health-check`
3. Access shell: `make docker-shell-backend`
4. Check environment: `docker-compose exec backend env`

## 📞 Getting Help

| Question | Resource |
|----------|----------|
| How do I deploy? | DEPLOYMENT_GUIDE.md |
| AWS EC2 setup? | docs/AWS_EC2_DEPLOYMENT.md |
| AWS ECS setup? | docs/AWS_ECS_DEPLOYMENT.md |
| Docker issues? | docker/README.md |
| Command reference? | `make help` |
| Service down? | `make health-check` |

## 🔄 Common Workflows

### Add New Dependency
```bash
# Add to requirements.txt
echo "new-package>=1.0.0" >> requirements.txt

# Rebuild
make docker-build
make docker-up
```

### Database Migration
```bash
# Create migration
make migrate-create name="add_new_table"

# Edit migration in alembic/versions/

# Apply migration
make migrate
```

### Update Configuration
```bash
# Edit .env
nano .env

# Restart services
docker-compose restart
```

---

**Need more details?** See the comprehensive guides:
- `DEPLOYMENT_GUIDE.md` - Complete deployment guide
- `make help` - All available commands
- `docker-compose logs <service>` - Debug issues

