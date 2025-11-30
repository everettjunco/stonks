# AWS ECS/Fargate Deployment Guide

This guide covers deploying Stonks using AWS ECS (Elastic Container Service) with Fargate for serverless container orchestration.

## Table of Contents

1. [Architecture Overview](#architecture-overview)
2. [Prerequisites](#prerequisites)
3. [ECR Setup (Container Registry)](#ecr-setup)
4. [VPC and Networking](#vpc-and-networking)
5. [RDS and ElastiCache Setup](#rds-and-elasticache-setup)
6. [ECS Cluster Setup](#ecs-cluster-setup)
7. [Task Definitions](#task-definitions)
8. [Service Configuration](#service-configuration)
9. [Load Balancer Setup](#load-balancer-setup)
10. [Auto-Scaling](#auto-scaling)
11. [CI/CD Pipeline](#cicd-pipeline)
12. [Monitoring & Logging](#monitoring--logging)
13. [Cost Optimization](#cost-optimization)
14. [Troubleshooting](#troubleshooting)

---

## Architecture Overview

```
Internet
    ↓
Application Load Balancer (ALB)
    ├── Target Group (Frontend) → ECS Service (Frontend)
    └── Target Group (Backend) → ECS Service (Backend)
                                       ↓
                                  ECS Service (Celery Workers)
                                       ↓
                ┌──────────────────────┴──────────────────────┐
                ↓                                              ↓
          RDS PostgreSQL                              ElastiCache Redis
```

**Components:**
- **ECS Cluster:** Orchestrates containers
- **Fargate:** Serverless compute for containers
- **ALB:** Routes traffic to frontend and backend
- **RDS:** Managed PostgreSQL database
- **ElastiCache:** Managed Redis for caching and Celery
- **ECR:** Container image registry
- **CloudWatch:** Logging and monitoring
- **Secrets Manager:** Secure credential storage

---

## Prerequisites

- AWS CLI configured with appropriate credentials
- Docker installed locally
- AWS account with permissions for ECS, ECR, RDS, VPC, IAM
- Domain name (optional, for production)

```bash
# Verify AWS CLI
aws --version

# Configure if needed
aws configure

# Set region
export AWS_REGION=us-east-1
export AWS_ACCOUNT_ID=$(aws sts get-caller-identity --query Account --output text)
```

---

## ECR Setup (Container Registry)

### 1. Create ECR Repositories

```bash
# Create backend repository
aws ecr create-repository \
    --repository-name stonks-backend \
    --region $AWS_REGION \
    --image-scanning-configuration scanOnPush=true \
    --encryption-configuration encryptionType=AES256

# Create frontend repository
aws ecr create-repository \
    --repository-name stonks-frontend \
    --region $AWS_REGION \
    --image-scanning-configuration scanOnPush=true \
    --encryption-configuration encryptionType=AES256

# Get repository URIs
export BACKEND_REPO=$(aws ecr describe-repositories --repository-names stonks-backend --query 'repositories[0].repositoryUri' --output text)
export FRONTEND_REPO=$(aws ecr describe-repositories --repository-names stonks-frontend --query 'repositories[0].repositoryUri' --output text)

echo "Backend: $BACKEND_REPO"
echo "Frontend: $FRONTEND_REPO"
```

### 2. Build and Push Images

```bash
# Login to ECR
aws ecr get-login-password --region $AWS_REGION | \
    docker login --username AWS --password-stdin $AWS_ACCOUNT_ID.dkr.ecr.$AWS_REGION.amazonaws.com

# Build images
docker build -f Dockerfile.backend -t stonks-backend:latest .
docker build -f Dockerfile.frontend -t stonks-frontend:latest .

# Tag images
docker tag stonks-backend:latest $BACKEND_REPO:latest
docker tag stonks-frontend:latest $FRONTEND_REPO:latest

# Push to ECR
docker push $BACKEND_REPO:latest
docker push $FRONTEND_REPO:latest
```

### 3. Automated Build Script

Create `scripts/push-to-ecr.sh`:

```bash
#!/bin/bash
set -e

AWS_REGION=${AWS_REGION:-us-east-1}
AWS_ACCOUNT_ID=$(aws sts get-caller-identity --query Account --output text)

# Login
aws ecr get-login-password --region $AWS_REGION | \
    docker login --username AWS --password-stdin $AWS_ACCOUNT_ID.dkr.ecr.$AWS_REGION.amazonaws.com

# Build
docker compose build

# Tag
docker tag stonks-backend:latest $AWS_ACCOUNT_ID.dkr.ecr.$AWS_REGION.amazonaws.com/stonks-backend:latest
docker tag stonks-frontend:latest $AWS_ACCOUNT_ID.dkr.ecr.$AWS_REGION.amazonaws.com/stonks-frontend:latest

# Push
docker push $AWS_ACCOUNT_ID.dkr.ecr.$AWS_REGION.amazonaws.com/stonks-backend:latest
docker push $AWS_ACCOUNT_ID.dkr.ecr.$AWS_REGION.amazonaws.com/stonks-frontend:latest

echo "✅ Images pushed to ECR successfully"
```

---

## VPC and Networking

### 1. Create VPC

```bash
# Create VPC
export VPC_ID=$(aws ec2 create-vpc \
    --cidr-block 10.0.0.0/16 \
    --tag-specifications 'ResourceType=vpc,Tags=[{Key=Name,Value=stonks-vpc}]' \
    --query 'Vpc.VpcId' \
    --output text)

# Enable DNS
aws ec2 modify-vpc-attribute --vpc-id $VPC_ID --enable-dns-hostnames
aws ec2 modify-vpc-attribute --vpc-id $VPC_ID --enable-dns-support
```

### 2. Create Subnets

```bash
# Public Subnet 1 (us-east-1a)
export PUBLIC_SUBNET_1=$(aws ec2 create-subnet \
    --vpc-id $VPC_ID \
    --cidr-block 10.0.1.0/24 \
    --availability-zone us-east-1a \
    --tag-specifications 'ResourceType=subnet,Tags=[{Key=Name,Value=stonks-public-1a}]' \
    --query 'Subnet.SubnetId' \
    --output text)

# Public Subnet 2 (us-east-1b)
export PUBLIC_SUBNET_2=$(aws ec2 create-subnet \
    --vpc-id $VPC_ID \
    --cidr-block 10.0.2.0/24 \
    --availability-zone us-east-1b \
    --tag-specifications 'ResourceType=subnet,Tags=[{Key=Name,Value=stonks-public-1b}]' \
    --query 'Subnet.SubnetId' \
    --output text)

# Private Subnet 1 (us-east-1a)
export PRIVATE_SUBNET_1=$(aws ec2 create-subnet \
    --vpc-id $VPC_ID \
    --cidr-block 10.0.10.0/24 \
    --availability-zone us-east-1a \
    --tag-specifications 'ResourceType=subnet,Tags=[{Key=Name,Value=stonks-private-1a}]' \
    --query 'Subnet.SubnetId' \
    --output text)

# Private Subnet 2 (us-east-1b)
export PRIVATE_SUBNET_2=$(aws ec2 create-subnet \
    --vpc-id $VPC_ID \
    --cidr-block 10.0.11.0/24 \
    --availability-zone us-east-1b \
    --tag-specifications 'ResourceType=subnet,Tags=[{Key=Name,Value=stonks-private-1b}]' \
    --query 'Subnet.SubnetId' \
    --output text)
```

### 3. Internet Gateway and NAT

```bash
# Create Internet Gateway
export IGW_ID=$(aws ec2 create-internet-gateway \
    --tag-specifications 'ResourceType=internet-gateway,Tags=[{Key=Name,Value=stonks-igw}]' \
    --query 'InternetGateway.InternetGatewayId' \
    --output text)

aws ec2 attach-internet-gateway --vpc-id $VPC_ID --internet-gateway-id $IGW_ID

# Allocate Elastic IP for NAT
export EIP_ALLOC_ID=$(aws ec2 allocate-address \
    --domain vpc \
    --query 'AllocationId' \
    --output text)

# Create NAT Gateway
export NAT_GW_ID=$(aws ec2 create-nat-gateway \
    --subnet-id $PUBLIC_SUBNET_1 \
    --allocation-id $EIP_ALLOC_ID \
    --tag-specifications 'ResourceType=natgateway,Tags=[{Key=Name,Value=stonks-nat}]' \
    --query 'NatGateway.NatGatewayId' \
    --output text)

# Wait for NAT Gateway
aws ec2 wait nat-gateway-available --nat-gateway-ids $NAT_GW_ID
```

### 4. Route Tables

```bash
# Public Route Table
export PUBLIC_RT=$(aws ec2 create-route-table \
    --vpc-id $VPC_ID \
    --tag-specifications 'ResourceType=route-table,Tags=[{Key=Name,Value=stonks-public-rt}]' \
    --query 'RouteTable.RouteTableId' \
    --output text)

aws ec2 create-route --route-table-id $PUBLIC_RT --destination-cidr-block 0.0.0.0/0 --gateway-id $IGW_ID
aws ec2 associate-route-table --route-table-id $PUBLIC_RT --subnet-id $PUBLIC_SUBNET_1
aws ec2 associate-route-table --route-table-id $PUBLIC_RT --subnet-id $PUBLIC_SUBNET_2

# Private Route Table
export PRIVATE_RT=$(aws ec2 create-route-table \
    --vpc-id $VPC_ID \
    --tag-specifications 'ResourceType=route-table,Tags=[{Key=Name,Value=stonks-private-rt}]' \
    --query 'RouteTable.RouteTableId' \
    --output text)

aws ec2 create-route --route-table-id $PRIVATE_RT --destination-cidr-block 0.0.0.0/0 --nat-gateway-id $NAT_GW_ID
aws ec2 associate-route-table --route-table-id $PRIVATE_RT --subnet-id $PRIVATE_SUBNET_1
aws ec2 associate-route-table --route-table-id $PRIVATE_RT --subnet-id $PRIVATE_SUBNET_2
```

---

## RDS and ElastiCache Setup

### 1. Create Security Groups

```bash
# RDS Security Group
export RDS_SG=$(aws ec2 create-security-group \
    --group-name stonks-rds-sg \
    --description "Security group for RDS PostgreSQL" \
    --vpc-id $VPC_ID \
    --query 'GroupId' \
    --output text)

# ElastiCache Security Group
export REDIS_SG=$(aws ec2 create-security-group \
    --group-name stonks-redis-sg \
    --description "Security group for ElastiCache Redis" \
    --vpc-id $VPC_ID \
    --query 'GroupId' \
    --output text)

# ECS Security Group (will be created later, referenced here)
export ECS_SG=$(aws ec2 create-security-group \
    --group-name stonks-ecs-sg \
    --description "Security group for ECS tasks" \
    --vpc-id $VPC_ID \
    --query 'GroupId' \
    --output text)

# Allow ECS to access RDS
aws ec2 authorize-security-group-ingress \
    --group-id $RDS_SG \
    --protocol tcp \
    --port 5432 \
    --source-group $ECS_SG

# Allow ECS to access Redis
aws ec2 authorize-security-group-ingress \
    --group-id $REDIS_SG \
    --protocol tcp \
    --port 6379 \
    --source-group $ECS_SG
```

### 2. Create RDS PostgreSQL

```bash
# Create DB subnet group
aws rds create-db-subnet-group \
    --db-subnet-group-name stonks-db-subnet \
    --db-subnet-group-description "Subnet group for Stonks RDS" \
    --subnet-ids $PRIVATE_SUBNET_1 $PRIVATE_SUBNET_2

# Create RDS instance
aws rds create-db-instance \
    --db-instance-identifier stonks-db \
    --db-instance-class db.t3.medium \
    --engine postgres \
    --engine-version 16.1 \
    --master-username stonks \
    --master-user-password "$(openssl rand -base64 32)" \
    --allocated-storage 50 \
    --storage-type gp3 \
    --db-subnet-group-name stonks-db-subnet \
    --vpc-security-group-ids $RDS_SG \
    --backup-retention-period 7 \
    --preferred-backup-window "03:00-04:00" \
    --preferred-maintenance-window "mon:04:00-mon:05:00" \
    --enable-performance-insights \
    --storage-encrypted

# Wait for RDS
aws rds wait db-instance-available --db-instance-identifier stonks-db

# Get endpoint
export RDS_ENDPOINT=$(aws rds describe-db-instances \
    --db-instance-identifier stonks-db \
    --query 'DBInstances[0].Endpoint.Address' \
    --output text)

echo "RDS Endpoint: $RDS_ENDPOINT"
```

### 3. Create ElastiCache Redis

```bash
# Create subnet group
aws elasticache create-cache-subnet-group \
    --cache-subnet-group-name stonks-redis-subnet \
    --cache-subnet-group-description "Subnet group for Stonks Redis" \
    --subnet-ids $PRIVATE_SUBNET_1 $PRIVATE_SUBNET_2

# Create Redis cluster
aws elasticache create-cache-cluster \
    --cache-cluster-id stonks-redis \
    --cache-node-type cache.t3.medium \
    --engine redis \
    --engine-version 7.0 \
    --num-cache-nodes 1 \
    --cache-subnet-group-name stonks-redis-subnet \
    --security-group-ids $REDIS_SG \
    --snapshot-retention-limit 5 \
    --snapshot-window "03:00-05:00"

# Wait for Redis
aws elasticache wait cache-cluster-available --cache-cluster-id stonks-redis

# Get endpoint
export REDIS_ENDPOINT=$(aws elasticache describe-cache-clusters \
    --cache-cluster-id stonks-redis \
    --show-cache-node-info \
    --query 'CacheClusters[0].CacheNodes[0].Endpoint.Address' \
    --output text)

echo "Redis Endpoint: $REDIS_ENDPOINT"
```

---

## ECS Cluster Setup

### 1. Create ECS Cluster

```bash
aws ecs create-cluster \
    --cluster-name stonks-cluster \
    --capacity-providers FARGATE FARGATE_SPOT \
    --default-capacity-provider-strategy \
        capacityProvider=FARGATE,weight=1 \
        capacityProvider=FARGATE_SPOT,weight=1

# Enable Container Insights
aws ecs update-cluster-settings \
    --cluster stonks-cluster \
    --settings name=containerInsights,value=enabled
```

### 2. Create IAM Roles

**Task Execution Role:**

```bash
# Create trust policy
cat > task-execution-trust-policy.json << EOF
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Effect": "Allow",
      "Principal": {
        "Service": "ecs-tasks.amazonaws.com"
      },
      "Action": "sts:AssumeRole"
    }
  ]
}
EOF

# Create role
aws iam create-role \
    --role-name stonksTaskExecutionRole \
    --assume-role-policy-document file://task-execution-trust-policy.json

# Attach policies
aws iam attach-role-policy \
    --role-name stonksTaskExecutionRole \
    --policy-arn arn:aws:iam::aws:policy/service-role/AmazonECSTaskExecutionRolePolicy

aws iam attach-role-policy \
    --role-name stonksTaskExecutionRole \
    --policy-arn arn:aws:iam::aws:policy/CloudWatchLogsFullAccess
```

**Task Role:**

```bash
# Create task role (for application permissions)
aws iam create-role \
    --role-name stonksTaskRole \
    --assume-role-policy-document file://task-execution-trust-policy.json

# Attach S3 access (for data/results storage)
cat > s3-access-policy.json << EOF
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Effect": "Allow",
      "Action": [
        "s3:GetObject",
        "s3:PutObject",
        "s3:ListBucket"
      ],
      "Resource": [
        "arn:aws:s3:::stonks-data/*",
        "arn:aws:s3:::stonks-data"
      ]
    }
  ]
}
EOF

aws iam put-role-policy \
    --role-name stonksTaskRole \
    --policy-name S3Access \
    --policy-document file://s3-access-policy.json
```

---

## Task Definitions

### 1. Backend Task Definition

Create `aws/task-definition-backend.json`:

```json
{
  "family": "stonks-backend",
  "networkMode": "awsvpc",
  "requiresCompatibilities": ["FARGATE"],
  "cpu": "1024",
  "memory": "2048",
  "executionRoleArn": "arn:aws:iam::ACCOUNT_ID:role/stonksTaskExecutionRole",
  "taskRoleArn": "arn:aws:iam::ACCOUNT_ID:role/stonksTaskRole",
  "containerDefinitions": [
    {
      "name": "backend",
      "image": "ACCOUNT_ID.dkr.ecr.REGION.amazonaws.com/stonks-backend:latest",
      "essential": true,
      "portMappings": [
        {
          "containerPort": 8000,
          "protocol": "tcp"
        }
      ],
      "environment": [
        {"name": "ENVIRONMENT", "value": "production"},
        {"name": "LOG_LEVEL", "value": "INFO"}
      ],
      "secrets": [
        {"name": "DATABASE_URL", "valueFrom": "arn:aws:secretsmanager:REGION:ACCOUNT_ID:secret:stonks/database_url"},
        {"name": "REDIS_URL", "valueFrom": "arn:aws:secretsmanager:REGION:ACCOUNT_ID:secret:stonks/redis_url"},
        {"name": "API_KEY", "valueFrom": "arn:aws:secretsmanager:REGION:ACCOUNT_ID:secret:stonks/api_key"},
        {"name": "SECRET_KEY", "valueFrom": "arn:aws:secretsmanager:REGION:ACCOUNT_ID:secret:stonks/secret_key"}
      ],
      "logConfiguration": {
        "logDriver": "awslogs",
        "options": {
          "awslogs-group": "/ecs/stonks-backend",
          "awslogs-region": "REGION",
          "awslogs-stream-prefix": "ecs"
        }
      },
      "healthCheck": {
        "command": ["CMD-SHELL", "curl -f http://localhost:8000/health || exit 1"],
        "interval": 30,
        "timeout": 5,
        "retries": 3,
        "startPeriod": 60
      }
    }
  ]
}
```

### 2. Frontend Task Definition

Create `aws/task-definition-frontend.json`:

```json
{
  "family": "stonks-frontend",
  "networkMode": "awsvpc",
  "requiresCompatibilities": ["FARGATE"],
  "cpu": "512",
  "memory": "1024",
  "executionRoleArn": "arn:aws:iam::ACCOUNT_ID:role/stonksTaskExecutionRole",
  "taskRoleArn": "arn:aws:iam::ACCOUNT_ID:role/stonksTaskRole",
  "containerDefinitions": [
    {
      "name": "frontend",
      "image": "ACCOUNT_ID.dkr.ecr.REGION.amazonaws.com/stonks-frontend:latest",
      "essential": true,
      "portMappings": [
        {
          "containerPort": 8050,
          "protocol": "tcp"
        }
      ],
      "environment": [
        {"name": "DASH_DEBUG", "value": "False"},
        {"name": "BACKEND_API_URL", "value": "http://backend.local:8000"}
      ],
      "secrets": [
        {"name": "API_KEY", "valueFrom": "arn:aws:secretsmanager:REGION:ACCOUNT_ID:secret:stonks/api_key"}
      ],
      "logConfiguration": {
        "logDriver": "awslogs",
        "options": {
          "awslogs-group": "/ecs/stonks-frontend",
          "awslogs-region": "REGION",
          "awslogs-stream-prefix": "ecs"
        }
      },
      "healthCheck": {
        "command": ["CMD-SHELL", "curl -f http://localhost:8050 || exit 1"],
        "interval": 30,
        "timeout": 5,
        "retries": 3,
        "startPeriod": 60
      }
    }
  ]
}
```

### 3. Register Task Definitions

```bash
# Update placeholders
sed -i "s/ACCOUNT_ID/$AWS_ACCOUNT_ID/g" aws/task-definition-*.json
sed -i "s/REGION/$AWS_REGION/g" aws/task-definition-*.json

# Create CloudWatch log groups
aws logs create-log-group --log-group-name /ecs/stonks-backend
aws logs create-log-group --log-group-name /ecs/stonks-frontend

# Register
aws ecs register-task-definition --cli-input-json file://aws/task-definition-backend.json
aws ecs register-task-definition --cli-input-json file://aws/task-definition-frontend.json
```

---

## Load Balancer Setup

### 1. Create ALB Security Group

```bash
export ALB_SG=$(aws ec2 create-security-group \
    --group-name stonks-alb-sg \
    --description "Security group for ALB" \
    --vpc-id $VPC_ID \
    --query 'GroupId' \
    --output text)

# Allow HTTP
aws ec2 authorize-security-group-ingress \
    --group-id $ALB_SG \
    --protocol tcp --port 80 --cidr 0.0.0.0/0

# Allow HTTPS
aws ec2 authorize-security-group-ingress \
    --group-id $ALB_SG \
    --protocol tcp --port 443 --cidr 0.0.0.0/0

# Allow ALB to access ECS
aws ec2 authorize-security-group-ingress \
    --group-id $ECS_SG \
    --protocol tcp --port 8000 --source-group $ALB_SG

aws ec2 authorize-security-group-ingress \
    --group-id $ECS_SG \
    --protocol tcp --port 8050 --source-group $ALB_SG
```

### 2. Create Application Load Balancer

```bash
export ALB_ARN=$(aws elbv2 create-load-balancer \
    --name stonks-alb \
    --subnets $PUBLIC_SUBNET_1 $PUBLIC_SUBNET_2 \
    --security-groups $ALB_SG \
    --scheme internet-facing \
    --type application \
    --ip-address-type ipv4 \
    --query 'LoadBalancers[0].LoadBalancerArn' \
    --output text)

# Get DNS name
export ALB_DNS=$(aws elbv2 describe-load-balancers \
    --load-balancer-arns $ALB_ARN \
    --query 'LoadBalancers[0].DNSName' \
    --output text)

echo "ALB DNS: $ALB_DNS"
```

### 3. Create Target Groups

```bash
# Backend target group
export BACKEND_TG=$(aws elbv2 create-target-group \
    --name stonks-backend-tg \
    --protocol HTTP \
    --port 8000 \
    --vpc-id $VPC_ID \
    --target-type ip \
    --health-check-path /health \
    --health-check-interval-seconds 30 \
    --health-check-timeout-seconds 5 \
    --healthy-threshold-count 2 \
    --unhealthy-threshold-count 3 \
    --query 'TargetGroups[0].TargetGroupArn' \
    --output text)

# Frontend target group
export FRONTEND_TG=$(aws elbv2 create-target-group \
    --name stonks-frontend-tg \
    --protocol HTTP \
    --port 8050 \
    --vpc-id $VPC_ID \
    --target-type ip \
    --health-check-path / \
    --health-check-interval-seconds 30 \
    --health-check-timeout-seconds 5 \
    --healthy-threshold-count 2 \
    --unhealthy-threshold-count 3 \
    --query 'TargetGroups[0].TargetGroupArn' \
    --output text)
```

### 4. Create Listeners

```bash
# HTTP Listener (redirects to frontend by default)
aws elbv2 create-listener \
    --load-balancer-arn $ALB_ARN \
    --protocol HTTP \
    --port 80 \
    --default-actions Type=forward,TargetGroupArn=$FRONTEND_TG

# Add rule for /api/* to backend
export LISTENER_ARN=$(aws elbv2 describe-listeners \
    --load-balancer-arn $ALB_ARN \
    --query 'Listeners[0].ListenerArn' \
    --output text)

aws elbv2 create-rule \
    --listener-arn $LISTENER_ARN \
    --priority 1 \
    --conditions Field=path-pattern,Values='/api/*' \
    --actions Type=forward,TargetGroupArn=$BACKEND_TG
```

---

## Service Configuration

### 1. Create ECS Services

```bash
# Backend service
aws ecs create-service \
    --cluster stonks-cluster \
    --service-name stonks-backend \
    --task-definition stonks-backend \
    --desired-count 2 \
    --launch-type FARGATE \
    --network-configuration "awsvpcConfiguration={subnets=[$PRIVATE_SUBNET_1,$PRIVATE_SUBNET_2],securityGroups=[$ECS_SG],assignPublicIp=DISABLED}" \
    --load-balancers "targetGroupArn=$BACKEND_TG,containerName=backend,containerPort=8000" \
    --health-check-grace-period-seconds 60

# Frontend service
aws ecs create-service \
    --cluster stonks-cluster \
    --service-name stonks-frontend \
    --task-definition stonks-frontend \
    --desired-count 2 \
    --launch-type FARGATE \
    --network-configuration "awsvpcConfiguration={subnets=[$PRIVATE_SUBNET_1,$PRIVATE_SUBNET_2],securityGroups=[$ECS_SG],assignPublicIp=DISABLED}" \
    --load-balancers "targetGroupArn=$FRONTEND_TG,containerName=frontend,containerPort=8050" \
    --health-check-grace-period-seconds 60

# Celery worker service (no load balancer)
aws ecs create-service \
    --cluster stonks-cluster \
    --service-name stonks-celery \
    --task-definition stonks-backend \
    --desired-count 2 \
    --launch-type FARGATE \
    --network-configuration "awsvpcConfiguration={subnets=[$PRIVATE_SUBNET_1,$PRIVATE_SUBNET_2],securityGroups=[$ECS_SG],assignPublicIp=DISABLED}"
```

---

## Auto-Scaling

### 1. Configure Auto-Scaling

```bash
# Register scalable target for backend
aws application-autoscaling register-scalable-target \
    --service-namespace ecs \
    --scalable-dimension ecs:service:DesiredCount \
    --resource-id service/stonks-cluster/stonks-backend \
    --min-capacity 2 \
    --max-capacity 10

# CPU-based scaling policy
aws application-autoscaling put-scaling-policy \
    --service-namespace ecs \
    --scalable-dimension ecs:service:DesiredCount \
    --resource-id service/stonks-cluster/stonks-backend \
    --policy-name cpu-scaling \
    --policy-type TargetTrackingScaling \
    --target-tracking-scaling-policy-configuration '{
      "TargetValue": 70.0,
      "PredefinedMetricSpecification": {
        "PredefinedMetricType": "ECSServiceAverageCPUUtilization"
      },
      "ScaleInCooldown": 300,
      "ScaleOutCooldown": 60
    }'
```

---

## CI/CD Pipeline

See the deployment automation script in `scripts/deploy-ecs.sh`.

---

## Monitoring & Logging

### CloudWatch Dashboards

```bash
# Create custom dashboard
aws cloudwatch put-dashboard \
    --dashboard-name Stonks \
    --dashboard-body file://aws/cloudwatch-dashboard.json
```

### Alarms

```bash
# High CPU alarm
aws cloudwatch put-metric-alarm \
    --alarm-name stonks-backend-high-cpu \
    --alarm-description "Alert when CPU exceeds 80%" \
    --metric-name CPUUtilization \
    --namespace AWS/ECS \
    --statistic Average \
    --period 300 \
    --threshold 80 \
    --comparison-operator GreaterThanThreshold \
    --evaluation-periods 2
```

---

## Cost Optimization

**Estimated Monthly Costs:**
- Fargate (4 tasks @ 1vCPU, 2GB): ~$120
- RDS db.t3.medium: ~$60
- ElastiCache cache.t3.medium: ~$50
- ALB: ~$20
- Data transfer: ~$20
- **Total: ~$270/month**

**Cost Saving Tips:**
- Use Fargate Spot for non-critical workloads (50% savings)
- Use Reserved Capacity for predictable workloads
- Enable auto-scaling to scale down during off-hours
- Use S3 for data storage instead of EFS

---

## Troubleshooting

See detailed troubleshooting in [TROUBLESHOOTING.md](./TROUBLESHOOTING.md).

---

**Next Steps:**
- Setup CI/CD with GitHub Actions or CodePipeline
- Configure Route53 for custom domain
- Enable WAF for security
- Setup CloudFormation templates for infrastructure as code

