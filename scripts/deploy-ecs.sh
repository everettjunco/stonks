#!/bin/bash
# AWS ECS Deployment Script
# Automates deployment of Stonks to AWS ECS/Fargate

set -e

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Configuration
AWS_REGION=${AWS_REGION:-us-east-1}
CLUSTER_NAME=${CLUSTER_NAME:-stonks-cluster}
BACKEND_SERVICE=${BACKEND_SERVICE:-stonks-backend}
FRONTEND_SERVICE=${FRONTEND_SERVICE:-stonks-frontend}
BACKEND_REPO=${BACKEND_REPO:-stonks-backend}
FRONTEND_REPO=${FRONTEND_REPO:-stonks-frontend}

# Get AWS account ID
AWS_ACCOUNT_ID=$(aws sts get-caller-identity --query Account --output text)

echo -e "${BLUE}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
echo -e "${GREEN}   Stonks ECS Deployment Script${NC}"
echo -e "${BLUE}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
echo ""
echo -e "${YELLOW}Configuration:${NC}"
echo "  AWS Account: $AWS_ACCOUNT_ID"
echo "  Region: $AWS_REGION"
echo "  Cluster: $CLUSTER_NAME"
echo ""

# Function to print step
step() {
    echo -e "\n${BLUE}▶${NC} ${1}"
}

# Function to print success
success() {
    echo -e "${GREEN}✓${NC} ${1}"
}

# Function to print error
error() {
    echo -e "${RED}✗${NC} ${1}"
    exit 1
}

# Check if AWS CLI is installed
if ! command -v aws &> /dev/null; then
    error "AWS CLI not found. Please install it first."
fi

# Check if Docker is installed
if ! command -v docker &> /dev/null; then
    error "Docker not found. Please install it first."
fi

# Confirm deployment
echo -e "${YELLOW}This will deploy to AWS ECS in region $AWS_REGION.${NC}"
read -p "Continue? (y/N) " -n 1 -r
echo
if [[ ! $REPLY =~ ^[Yy]$ ]]; then
    echo "Deployment cancelled."
    exit 0
fi

# Step 1: Login to ECR
step "Logging in to Amazon ECR..."
aws ecr get-login-password --region $AWS_REGION | \
    docker login --username AWS --password-stdin $AWS_ACCOUNT_ID.dkr.ecr.$AWS_REGION.amazonaws.com || \
    error "Failed to login to ECR"
success "Logged in to ECR"

# Step 2: Build Docker images
step "Building Docker images..."
docker build -f Dockerfile.backend -t $BACKEND_REPO:latest . || error "Failed to build backend image"
docker build -f Dockerfile.frontend -t $FRONTEND_REPO:latest . || error "Failed to build frontend image"
success "Images built successfully"

# Step 3: Tag images
step "Tagging images..."
docker tag $BACKEND_REPO:latest $AWS_ACCOUNT_ID.dkr.ecr.$AWS_REGION.amazonaws.com/$BACKEND_REPO:latest
docker tag $FRONTEND_REPO:latest $AWS_ACCOUNT_ID.dkr.ecr.$AWS_REGION.amazonaws.com/$FRONTEND_REPO:latest
success "Images tagged"

# Step 4: Push images to ECR
step "Pushing images to ECR..."
docker push $AWS_ACCOUNT_ID.dkr.ecr.$AWS_REGION.amazonaws.com/$BACKEND_REPO:latest || \
    error "Failed to push backend image"
docker push $AWS_ACCOUNT_ID.dkr.ecr.$AWS_REGION.amazonaws.com/$FRONTEND_REPO:latest || \
    error "Failed to push frontend image"
success "Images pushed to ECR"

# Step 5: Update ECS services
step "Updating ECS services..."

# Force new deployment for backend
aws ecs update-service \
    --cluster $CLUSTER_NAME \
    --service $BACKEND_SERVICE \
    --force-new-deployment \
    --region $AWS_REGION > /dev/null || \
    error "Failed to update backend service"
success "Backend service update initiated"

# Force new deployment for frontend
aws ecs update-service \
    --cluster $CLUSTER_NAME \
    --service $FRONTEND_SERVICE \
    --force-new-deployment \
    --region $AWS_REGION > /dev/null || \
    error "Failed to update frontend service"
success "Frontend service update initiated"

# Step 6: Wait for deployments
step "Waiting for deployments to complete..."
echo "This may take several minutes..."

# Wait for backend
aws ecs wait services-stable \
    --cluster $CLUSTER_NAME \
    --services $BACKEND_SERVICE \
    --region $AWS_REGION || \
    error "Backend deployment failed or timed out"
success "Backend service is stable"

# Wait for frontend
aws ecs wait services-stable \
    --cluster $CLUSTER_NAME \
    --services $FRONTEND_SERVICE \
    --region $AWS_REGION || \
    error "Frontend deployment failed or timed out"
success "Frontend service is stable"

# Step 7: Get service status
step "Deployment Summary:"
echo ""

# Backend status
BACKEND_RUNNING=$(aws ecs describe-services \
    --cluster $CLUSTER_NAME \
    --services $BACKEND_SERVICE \
    --region $AWS_REGION \
    --query 'services[0].runningCount' \
    --output text)
BACKEND_DESIRED=$(aws ecs describe-services \
    --cluster $CLUSTER_NAME \
    --services $BACKEND_SERVICE \
    --region $AWS_REGION \
    --query 'services[0].desiredCount' \
    --output text)

# Frontend status
FRONTEND_RUNNING=$(aws ecs describe-services \
    --cluster $CLUSTER_NAME \
    --services $FRONTEND_SERVICE \
    --region $AWS_REGION \
    --query 'services[0].runningCount' \
    --output text)
FRONTEND_DESIRED=$(aws ecs describe-services \
    --cluster $CLUSTER_NAME \
    --services $FRONTEND_SERVICE \
    --region $AWS_REGION \
    --query 'services[0].desiredCount' \
    --output text)

echo "Backend:  $BACKEND_RUNNING/$BACKEND_DESIRED tasks running"
echo "Frontend: $FRONTEND_RUNNING/$FRONTEND_DESIRED tasks running"

# Get ALB DNS
step "Application URL:"
ALB_ARN=$(aws elbv2 describe-load-balancers \
    --region $AWS_REGION \
    --query 'LoadBalancers[?contains(LoadBalancerName, `stonks`)].LoadBalancerArn' \
    --output text)

if [ -n "$ALB_ARN" ]; then
    ALB_DNS=$(aws elbv2 describe-load-balancers \
        --load-balancer-arns $ALB_ARN \
        --region $AWS_REGION \
        --query 'LoadBalancers[0].DNSName' \
        --output text)
    echo ""
    echo -e "${GREEN}Application is accessible at:${NC}"
    echo "  http://$ALB_DNS"
else
    echo ""
    echo -e "${YELLOW}No load balancer found. Check ECS service configuration.${NC}"
fi

echo ""
echo -e "${BLUE}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
echo -e "${GREEN}✓ Deployment completed successfully!${NC}"
echo -e "${BLUE}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
echo ""
echo "Next steps:"
echo "  • Monitor deployment: aws ecs describe-services --cluster $CLUSTER_NAME --services $BACKEND_SERVICE $FRONTEND_SERVICE"
echo "  • View logs: aws logs tail /ecs/stonks-backend --follow"
echo "  • Update DNS: Point your domain to the ALB DNS name"
echo ""

