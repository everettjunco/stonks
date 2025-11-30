#!/bin/bash
# save as: deploy-to-aws-quick.sh

set -e

echo "🚀 Stonks Quick AWS Deployment"
echo "================================"

# Get instance IP from user
read -p "Enter your EC2 public IP: " INSTANCE_IP
read -p "Enter your SSH key path: " SSH_KEY

echo ""
echo "📦 Deploying to $INSTANCE_IP..."

# Create deployment script
cat > /tmp/stonks-deploy.sh << 'DEPLOY_SCRIPT'
#!/bin/bash
set -e

# Install Docker
echo "Installing Docker..."
sudo apt-get update -qq
sudo apt-get install -y docker.io docker-compose git

# Setup Docker permissions
sudo usermod -aG docker ubuntu

# Clone repository
echo "Cloning repository..."
cd ~
git clone https://github.com/everettjunco/stonks.git || (cd stonks && git pull)
cd stonks

# Configure environment
cp env.template .env

# Update .env for production
sed -i "s/ENVIRONMENT=development/ENVIRONMENT=production/" .env
sed -i "s/DASH_DEBUG=True/DASH_DEBUG=False/" .env
sed -i "s|BACKEND_API_URL=http://localhost:8000|BACKEND_API_URL=http://REPLACE_IP:8000|" .env
sed -i "s|CORS_ORIGINS=http://localhost:8050|CORS_ORIGINS=http://REPLACE_IP:8050|" .env

# Generate secure keys
API_KEY=$(openssl rand -hex 32)
SECRET_KEY=$(openssl rand -hex 32)
POSTGRES_PASSWORD=$(openssl rand -hex 16)

sed -i "s/API_KEY=.*/API_KEY=$API_KEY/" .env
sed -i "s/SECRET_KEY=.*/SECRET_KEY=$SECRET_KEY/" .env
sed -i "s/POSTGRES_PASSWORD=.*/POSTGRES_PASSWORD=$POSTGRES_PASSWORD/" .env

# Deploy
echo "Starting services..."
docker-compose up -d

echo ""
echo "✅ Deployment complete!"
echo "Frontend: http://REPLACE_IP:8050"
echo "Backend:  http://REPLACE_IP:8000/docs"
DEPLOY_SCRIPT

# Replace IP in script
sed -i "s/REPLACE_IP/$INSTANCE_IP/g" /tmp/stonks-deploy.sh

# Copy and execute
echo "Copying deployment script to EC2..."
scp -i "$SSH_KEY" /tmp/stonks-deploy.sh ubuntu@$INSTANCE_IP:/tmp/

echo "Running deployment..."
ssh -i "$SSH_KEY" ubuntu@$INSTANCE_IP "bash /tmp/stonks-deploy.sh"

echo ""
echo "🎉 Deployment complete!"
echo ""
echo "Access your application:"
echo "  Frontend: http://$INSTANCE_IP:8050"
echo "  Backend:  http://$INSTANCE_IP:8000/docs"
