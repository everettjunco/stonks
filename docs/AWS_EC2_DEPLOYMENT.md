# AWS EC2 Deployment Guide

This guide covers deploying Stonks as a monolith on AWS EC2 instances.

## Table of Contents

1. [Prerequisites](#prerequisites)
2. [EC2 Instance Setup](#ec2-instance-setup)
3. [Installation](#installation)
4. [Configuration](#configuration)
5. [Running as Monolith](#running-as-monolith)
6. [Running with Docker Compose](#running-with-docker-compose)
7. [SSL/TLS Configuration](#ssltls-configuration)
8. [Monitoring & Logging](#monitoring--logging)
9. [Backup & Recovery](#backup--recovery)
10. [Scaling](#scaling)
11. [Troubleshooting](#troubleshooting)

---

## Prerequisites

- AWS Account with appropriate permissions
- AWS CLI configured (`aws configure`)
- SSH key pair for EC2 access
- Domain name (optional, for production SSL)

---

## EC2 Instance Setup

### 1. Launch EC2 Instance

**Recommended Specifications:**
- **Instance Type:** `t3.xlarge` (4 vCPU, 16 GB RAM) for production
- **Instance Type:** `t3.large` (2 vCPU, 8 GB RAM) for development
- **AMI:** Ubuntu 22.04 LTS
- **Storage:** 50 GB gp3 EBS volume (minimum)
- **Security Group:** See below

**Launch via AWS CLI:**

```bash
# Create security group
aws ec2 create-security-group \
    --group-name stonks-sg \
    --description "Security group for Stonks application" \
    --vpc-id vpc-xxxxx

# Add inbound rules
aws ec2 authorize-security-group-ingress \
    --group-id sg-xxxxx \
    --protocol tcp --port 22 --cidr 0.0.0.0/0  # SSH (restrict in production)

aws ec2 authorize-security-group-ingress \
    --group-id sg-xxxxx \
    --protocol tcp --port 80 --cidr 0.0.0.0/0  # HTTP

aws ec2 authorize-security-group-ingress \
    --group-id sg-xxxxx \
    --protocol tcp --port 443 --cidr 0.0.0.0/0  # HTTPS

aws ec2 authorize-security-group-ingress \
    --group-id sg-xxxxx \
    --protocol tcp --port 8000 --cidr 0.0.0.0/0  # Backend API (optional)

aws ec2 authorize-security-group-ingress \
    --group-id sg-xxxxx \
    --protocol tcp --port 8050 --cidr 0.0.0.0/0  # Frontend (optional)

# Launch instance
aws ec2 run-instances \
    --image-id ami-xxxxx \
    --count 1 \
    --instance-type t3.xlarge \
    --key-name your-key-pair \
    --security-group-ids sg-xxxxx \
    --block-device-mappings "DeviceName=/dev/sda1,Ebs={VolumeSize=50,VolumeType=gp3}" \
    --tag-specifications 'ResourceType=instance,Tags=[{Key=Name,Value=stonks-app}]'
```

**Or via AWS Console:**
1. Go to EC2 Dashboard → Launch Instance
2. Select Ubuntu 22.04 LTS AMI
3. Choose instance type (t3.xlarge recommended)
4. Configure security group with ports: 22, 80, 443, 8000, 8050
5. Add 50 GB storage
6. Launch with your key pair

### 2. Connect to Instance

```bash
# Get public IP
export INSTANCE_IP=$(aws ec2 describe-instances \
    --filters "Name=tag:Name,Values=stonks-app" \
    --query 'Reservations[0].Instances[0].PublicIpAddress' \
    --output text)

# SSH into instance
ssh -i ~/.ssh/your-key.pem ubuntu@$INSTANCE_IP
```

---

## Installation

### Option A: Docker Deployment (Recommended)

#### 1. Install Docker

```bash
# Update system
sudo apt-get update && sudo apt-get upgrade -y

# Install dependencies
sudo apt-get install -y \
    apt-transport-https \
    ca-certificates \
    curl \
    gnupg \
    lsb-release

# Add Docker's official GPG key
curl -fsSL https://download.docker.com/linux/ubuntu/gpg | sudo gpg --dearmor -o /usr/share/keyrings/docker-archive-keyring.gpg

# Set up repository
echo "deb [arch=$(dpkg --print-architecture) signed-by=/usr/share/keyrings/docker-archive-keyring.gpg] https://download.docker.com/linux/ubuntu $(lsb_release -cs) stable" | sudo tee /etc/apt/sources.list.d/docker.list > /dev/null

# Install Docker
sudo apt-get update
sudo apt-get install -y docker-ce docker-ce-cli containerd.io docker-compose-plugin

# Add user to docker group
sudo usermod -aG docker $USER
newgrp docker

# Verify installation
docker --version
docker compose version
```

#### 2. Clone Repository

```bash
# Install Git
sudo apt-get install -y git

# Clone repository
cd ~
git clone https://github.com/your-org/stonks.git
cd stonks
```

#### 3. Configure Environment

```bash
# Copy environment template
cp env.template .env

# Edit configuration
nano .env
```

**Update the following variables:**

```bash
# Production environment
ENVIRONMENT=production
LOG_LEVEL=INFO

# Generate secure keys
API_KEY=$(openssl rand -hex 32)
SECRET_KEY=$(openssl rand -hex 32)

# Database (use strong password)
POSTGRES_PASSWORD=$(openssl rand -hex 16)

# Backend URL (use your domain or public IP)
BACKEND_API_URL=http://YOUR_PUBLIC_IP_OR_DOMAIN:8000
CORS_ORIGINS=http://YOUR_PUBLIC_IP_OR_DOMAIN:8050

# Disable debug mode
DASH_DEBUG=False
```

#### 4. Deploy with Docker Compose

```bash
# Build images
docker compose build

# Start services
docker compose up -d

# Check status
docker compose ps

# View logs
docker compose logs -f
```

#### 5. Run Database Migrations

```bash
docker compose exec backend alembic upgrade head
```

---

### Option B: Native Installation (Monolith)

#### 1. Install System Dependencies

```bash
# Update system
sudo apt-get update && sudo apt-get upgrade -y

# Install Python 3.13
sudo add-apt-repository ppa:deadsnakes/ppa
sudo apt-get update
sudo apt-get install -y python3.13 python3.13-venv python3.13-dev

# Install PostgreSQL
sudo apt-get install -y postgresql postgresql-contrib

# Install Redis
sudo apt-get install -y redis-server

# Install build dependencies
sudo apt-get install -y gcc g++ make libpq-dev
```

#### 2. Setup PostgreSQL

```bash
# Switch to postgres user
sudo -u postgres psql

# Create database and user
CREATE DATABASE stonks;
CREATE USER stonks WITH PASSWORD 'your-secure-password';
GRANT ALL PRIVILEGES ON DATABASE stonks TO stonks;
\q
```

#### 3. Configure Redis

```bash
# Edit Redis config
sudo nano /etc/redis/redis.conf

# Set supervised to systemd
supervised systemd

# Restart Redis
sudo systemctl restart redis
sudo systemctl enable redis
```

#### 4. Clone and Setup Application

```bash
# Clone repository
cd /opt
sudo git clone https://github.com/your-org/stonks.git
sudo chown -R ubuntu:ubuntu stonks
cd stonks

# Create virtual environment
python3.13 -m venv venv
source venv/bin/activate

# Install dependencies
pip install --upgrade pip
pip install -r requirements.txt
pip install -r frontend/requirements.txt
```

#### 5. Configure Environment

```bash
# Create .env file
cp env.template .env
nano .env
```

Update with your configuration (similar to Docker setup above).

#### 6. Run Database Migrations

```bash
source venv/bin/activate
alembic upgrade head
```

#### 7. Create Systemd Services

**Backend Service:**

```bash
sudo nano /etc/systemd/system/stonks-backend.service
```

```ini
[Unit]
Description=Stonks Backend API
After=network.target postgresql.service redis.service

[Service]
Type=notify
User=ubuntu
WorkingDirectory=/opt/stonks
Environment="PATH=/opt/stonks/venv/bin"
EnvironmentFile=/opt/stonks/.env
ExecStart=/opt/stonks/venv/bin/uvicorn server:app --host 0.0.0.0 --port 8000 --workers 4
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
```

**Frontend Service:**

```bash
sudo nano /etc/systemd/system/stonks-frontend.service
```

```ini
[Unit]
Description=Stonks Frontend
After=network.target stonks-backend.service

[Service]
Type=simple
User=ubuntu
WorkingDirectory=/opt/stonks
Environment="PATH=/opt/stonks/venv/bin"
EnvironmentFile=/opt/stonks/.env
ExecStart=/opt/stonks/venv/bin/python -m frontend.app
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
```

**Celery Worker Service:**

```bash
sudo nano /etc/systemd/system/stonks-celery.service
```

```ini
[Unit]
Description=Stonks Celery Worker
After=network.target redis.service

[Service]
Type=forking
User=ubuntu
WorkingDirectory=/opt/stonks
Environment="PATH=/opt/stonks/venv/bin"
EnvironmentFile=/opt/stonks/.env
ExecStart=/opt/stonks/venv/bin/celery -A celery_app worker --loglevel=INFO --concurrency=4 --detach
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
```

**Enable and Start Services:**

```bash
sudo systemctl daemon-reload
sudo systemctl enable stonks-backend stonks-frontend stonks-celery
sudo systemctl start stonks-backend stonks-frontend stonks-celery

# Check status
sudo systemctl status stonks-backend
sudo systemctl status stonks-frontend
sudo systemctl status stonks-celery
```

---

## SSL/TLS Configuration

### Using Certbot (Let's Encrypt)

#### 1. Install Nginx

```bash
sudo apt-get install -y nginx
```

#### 2. Configure Nginx

```bash
sudo nano /etc/nginx/sites-available/stonks
```

```nginx
server {
    listen 80;
    server_name your-domain.com;

    # Backend API
    location /api/ {
        proxy_pass http://localhost:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }

    # WebSocket
    location /ws/ {
        proxy_pass http://localhost:8000;
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection "upgrade";
    }

    # Frontend
    location / {
        proxy_pass http://localhost:8050;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
    }
}
```

```bash
# Enable site
sudo ln -s /etc/nginx/sites-available/stonks /etc/nginx/sites-enabled/
sudo nginx -t
sudo systemctl restart nginx
```

#### 3. Install Certbot

```bash
sudo apt-get install -y certbot python3-certbot-nginx

# Obtain certificate
sudo certbot --nginx -d your-domain.com

# Auto-renewal is configured automatically
sudo certbot renew --dry-run
```

---

## Monitoring & Logging

### 1. Application Logs

**Docker Deployment:**
```bash
# View all logs
docker compose logs -f

# View specific service
docker compose logs -f backend
docker compose logs -f frontend
```

**Native Deployment:**
```bash
# View systemd logs
sudo journalctl -u stonks-backend -f
sudo journalctl -u stonks-frontend -f
sudo journalctl -u stonks-celery -f
```

### 2. Setup CloudWatch Logs (Optional)

```bash
# Install CloudWatch agent
wget https://s3.amazonaws.com/amazoncloudwatch-agent/ubuntu/amd64/latest/amazon-cloudwatch-agent.deb
sudo dpkg -i amazon-cloudwatch-agent.deb

# Configure agent (follow AWS documentation)
```

### 3. Prometheus Metrics

Access metrics at:
- `http://your-server:8000/metrics/prometheus`

---

## Backup & Recovery

### Database Backups

**Create Backup Script:**

```bash
sudo nano /usr/local/bin/backup-stonks-db.sh
```

```bash
#!/bin/bash
BACKUP_DIR="/var/backups/stonks"
TIMESTAMP=$(date +%Y%m%d_%H%M%S)

mkdir -p $BACKUP_DIR

# Backup PostgreSQL
docker compose exec -T postgres pg_dump -U stonks stonks | gzip > $BACKUP_DIR/db_$TIMESTAMP.sql.gz

# Keep only last 7 days
find $BACKUP_DIR -name "db_*.sql.gz" -mtime +7 -delete

echo "Backup completed: $BACKUP_DIR/db_$TIMESTAMP.sql.gz"
```

```bash
sudo chmod +x /usr/local/bin/backup-stonks-db.sh

# Add to crontab (daily at 2 AM)
(crontab -l 2>/dev/null; echo "0 2 * * * /usr/local/bin/backup-stonks-db.sh") | crontab -
```

### Restore from Backup

```bash
# Stop services
docker compose down

# Restore database
gunzip -c /var/backups/stonks/db_20251130_020000.sql.gz | \
    docker compose exec -T postgres psql -U stonks stonks

# Start services
docker compose up -d
```

---

## Scaling

### Vertical Scaling (Single Instance)

1. Stop services
2. Resize EC2 instance via AWS Console
3. Start instance and services

### Horizontal Scaling (Load Balancer)

See [AWS_ECS_DEPLOYMENT.md](./AWS_ECS_DEPLOYMENT.md) for containerized deployment with auto-scaling.

---

## Troubleshooting

### Check Service Health

```bash
# Health check
curl http://localhost:8000/health
curl http://localhost:8050

# Check Docker services
docker compose ps
docker compose logs backend
```

### Common Issues

**1. Database Connection Failed**
```bash
# Check PostgreSQL is running
docker compose ps postgres
# Or for native:
sudo systemctl status postgresql

# Check credentials in .env
```

**2. Out of Memory**
```bash
# Check memory usage
free -h
docker stats

# Reduce Celery workers or increase instance size
```

**3. Permission Errors**
```bash
# Fix ownership
sudo chown -R ubuntu:ubuntu /opt/stonks

# Fix Docker permissions
sudo usermod -aG docker $USER
```

### Logs Location

- **Docker logs:** `docker compose logs`
- **System logs:** `/var/log/syslog`
- **Application logs:** `/opt/stonks/logs/` (native deployment)
- **Nginx logs:** `/var/log/nginx/`

---

## Security Checklist

- [ ] Change default passwords
- [ ] Use strong API keys and secrets
- [ ] Enable firewall (ufw)
- [ ] Restrict SSH access (use security groups)
- [ ] Enable SSL/TLS
- [ ] Regular security updates
- [ ] Enable CloudWatch monitoring
- [ ] Setup automated backups
- [ ] Use IAM roles instead of access keys
- [ ] Enable audit logging

---

## Performance Tuning

### PostgreSQL

```sql
-- Adjust based on instance size
ALTER SYSTEM SET max_connections = 100;
ALTER SYSTEM SET shared_buffers = '4GB';
ALTER SYSTEM SET effective_cache_size = '12GB';
ALTER SYSTEM SET work_mem = '64MB';
```

### Uvicorn Workers

Adjust in `.env`:
```bash
# Rule of thumb: (2 x CPU cores) + 1
UVICORN_WORKERS=9  # For 4 CPU instance
```

---

## Cost Estimation

**Monthly costs (US East region):**
- t3.xlarge instance: ~$120/month
- 50 GB EBS: ~$5/month
- Data transfer: ~$10-50/month
- **Total: ~$135-175/month**

---

## Next Steps

- Setup monitoring with CloudWatch
- Configure automated backups to S3
- Setup CI/CD pipeline
- Implement blue-green deployment
- Consider containerized deployment ([AWS_ECS_DEPLOYMENT.md](./AWS_ECS_DEPLOYMENT.md))

---

**Support:** For issues, see [TROUBLESHOOTING.md](./TROUBLESHOOTING.md)

