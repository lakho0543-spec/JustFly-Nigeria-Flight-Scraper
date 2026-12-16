#!/bin/bash

# JustFly Production Deployment Script
# Run this on the Webdock server after code updates
# Usage: ./deploy.sh [production|staging]

set -e

echo "======================================"
echo "🚀 JustFly Production Deployment"
echo "======================================"
echo "Server: 193.181.211.27"
echo "Domain: justfly.com.ng"
echo "======================================"

# Colors
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m'

# Configuration
PROJECT_DIR="/var/www/justfly"
BACKEND_DIR="$PROJECT_DIR/backend"
FRONTEND_DIR="$PROJECT_DIR/frontend"
LOG_DIR="$PROJECT_DIR/logs"
ENV_FILE="$BACKEND_DIR/.env"

# Check if running as justfly user
if [[ $(whoami) != "justfly" ]]; then
    echo -e "${RED}This script must be run as justfly user${NC}"
    echo -e "Run: ${YELLOW}su - justfly${NC}"
    exit 1
fi

# Create log directory if not exists
mkdir -p $LOG_DIR

# Function to log messages
log() {
    echo "[$(date '+%Y-%m-%d %H:%M:%S')] $1" | tee -a "$LOG_DIR/deploy.log"
}

log "Starting production deployment..."

# Pull latest code from GitHub
log "📦 Pulling latest code from GitHub..."
cd $PROJECT_DIR
git pull origin main

# Backend deployment
log "🔧 Deploying backend..."

cd $BACKEND_DIR

# Create/update virtual environment
log "Creating virtual environment..."
python3 -m venv venv
source venv/bin/activate

# Install/update dependencies
log "Installing Python dependencies..."
pip install --upgrade pip
pip install -r requirements.txt
pip install gunicorn

# Create .env file if not exists
if [ ! -f "$ENV_FILE" ]; then
    log "Creating .env file..."
    cat > $ENV_FILE << EOF
DEBUG=False
SECRET_KEY=$(python3 -c "import secrets; print(secrets.token_urlsafe(50))")
ALLOWED_HOSTS=justfly.com.ng,www.justfly.com.ng,localhost
DB_NAME=justfly
DB_USER=justfly_user
DB_PASSWORD=${DB_PASSWORD}
DB_HOST=localhost
DB_PORT=${DB_PORT}
CAPTCHA_API_KEY=${CAPTCHA_API_KEY}
PROXY_ENABLED=True
PROXY_HOST=${PROXY_HOST}
PROXY_PORT=${PROXY_PORT}
PROXY_USER=${PROXY_USER}
PROXY_PASS=${PROXY_PASS}
REDIS_URL=redis://localhost:6379/0
FRONTEND_URL=https://justfly.com.ng
EOF
    log "✅ .env file created"
fi

# Run database migrations
log "Running database migrations..."
python manage.py migrate

# Collect static files
log "Collecting static files..."
python manage.py collectstatic --noinput

# Frontend deployment
log "🎨 Deploying frontend..."

cd $FRONTEND_DIR

# Install Node dependencies
log "Installing Node dependencies..."
npm ci --only=production

# Build frontend
log "Building frontend..."
npm run build

# Copy build to nginx serving directory
log "Copying build files..."
cp -r dist/* /var/www/justfly/frontend/dist/

# Copy nginx configuration
log "📝 Copying nginx configuration..."
sudo cp $PROJECT_DIR/deployment/nginx/justfly.conf /etc/nginx/sites-available/justfly

# Enable site if not already enabled
if [ ! -f /etc/nginx/sites-enabled/justfly ]; then
    sudo ln -s /etc/nginx/sites-available/justfly /etc/nginx/sites-enabled/
fi

# Copy supervisor configuration
log "📝 Copying supervisor configuration..."
sudo cp $PROJECT_DIR/deployment/supervisor/justfly.conf /etc/supervisor/conf.d/
sudo cp $PROJECT_DIR/deployment/supervisor/justfly-celery.conf /etc/supervisor/confd/ 2>/dev/null || true

# Set proper permissions
log "🔐 Setting permissions..."
sudo chown -R justfly:www-data $PROJECT_DIR
sudo chmod -R 755 $PROJECT_DIR
sudo chmod -R 775 $PROJECT_DIR/logs

# Restart services
log "🔄 Restarting services..."

# Reread and update supervisor
sudo supervisorctl reread
sudo supervisorctl update

# Restart application
sudo supervisorctl restart justfly

# Test Nginx configuration
sudo nginx -t
if [ $? -eq 0 ]; then
    sudo systemctl reload nginx
    log "✅ Nginx reloaded successfully"
else
    log "❌ Nginx configuration test failed"
    exit 1
fi

# Health check
log "🏥 Running health check..."
sleep 5
HEALTH_CHECK=$(curl -s http://localhost/health)
if [[ "$HEALTH_CHECK" == "healthy" ]]; then
    log "✅ Health check passed"
else
    log "❌ Health check failed"
fi

# Check if SSL is configured
if [ ! -f /etc/letsencrypt/live/justfly.com.ng/fullchain.pem ]; then
    log "⚠️ SSL not configured. Run: sudo certbot --nginx -d justfly.com.ng -d www.justfly.com.ng"
fi

log "======================================"
log "✅ Deployment completed successfully!"
log "======================================"

# Display deployment info
echo ""
echo -e "${GREEN}Deployment Summary:${NC}"
echo -e "  Environment: ${YELLOW}Production${NC}"
echo -e "  Server: ${YELLOW}193.181.211.27${NC}"
echo -e "  Domain: ${YELLOW}https://justfly.com.ng${NC}"
echo -e "  Backend API: ${YELLOW}https://justfly.com.ng/api/health/${NC}"
echo -e "  Logs: ${YELLOW}$LOG_DIR/deploy.log${NC}"
echo ""
echo -e "${GREEN}Happy flying! ✈️${NC}"