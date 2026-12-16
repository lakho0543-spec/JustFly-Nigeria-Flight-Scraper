#!/bin/bash

# JustFly Server Setup Script for Webdock Ubuntu 24.04
# Run this as root on your Webdock server
# Usage: sudo ./setup_server.sh

set -e

echo "======================================"
echo "🚀 JustFly Server Setup Script"
echo "======================================"
echo "Server IP: 193.181.211.27"
echo "Domain: justfly.com.ng"
echo "======================================"

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m'

# Check if running as root
if [[ $EUID -ne 0 ]]; then
   echo -e "${RED}This script must be run as root${NC}" 
   exit 1
fi

echo -e "${GREEN}✅ Starting server setup...${NC}"

# Update system
echo -e "${YELLOW}📦 Updating system packages...${NC}"
apt update && apt upgrade -y

# Install essential packages
echo -e "${YELLOW}📦 Installing essential packages...${NC}"
apt install -y \
    python3-pip \
    python3-venv \
    python3-dev \
    nginx \
    postgresql \
    postgresql-contrib \
    redis-server \
    git \
    curl \
    wget \
    unzip \
    supervisor \
    certbot \
    python3-certbot-nginx \
    build-essential \
    libssl-dev \
    libffi-dev \
    ufw

# Install Node.js 18.x
echo -e "${YELLOW}📦 Installing Node.js 18...${NC}"
curl -fsSL https://deb.nodesource.com/setup_18.x | bash -
apt install -y nodejs

# Install Chrome for scraping
echo -e "${YELLOW}📦 Installing Chrome browser for scraping...${NC}"
wget -q -O - https://dl-ssl.google.com/linux/linux_signing_key.pub | apt-key add -
echo "deb [arch=amd64] http://dl.google.com/linux/chrome/deb/ stable main" >> /etc/apt/sources.list.d/google.list
apt update
apt install -y google-chrome-stable

# Install ChromeDriver
echo -e "${YELLOW}📦 Installing ChromeDriver...${NC}"
CHROME_VERSION=$(google-chrome --version | awk '{print $3}' | cut -d'.' -f1)
wget -q "https://edgedl.me.gvt1.com/edgedl/chrome/chrome-for-testing/${CHROME_VERSION}.0.0/linux64/chromedriver-linux64.zip"
unzip chromedriver-linux64.zip
mv chromedriver-linux64/chromedriver /usr/local/bin/
chmod +x /usr/local/bin/chromedriver
rm -rf chromedriver-linux64*

# Install XVFB for headless Chrome
apt install -y xvfb

# Create project user
echo -e "${YELLOW}👤 Creating justfly user...${NC}"
useradd -m -s /bin/bash justfly || true
usermod -aG sudo justfly

# Create project directory
echo -e "${YELLOW}📁 Creating project directory...${NC}"
mkdir -p /var/www/justfly
chown -R justfly:justfly /var/www/justfly

# Setup PostgreSQL
echo -e "${YELLOW}🐘 Setting up PostgreSQL...${NC}"
sudo -u postgres psql << EOF
CREATE DATABASE justfly;
CREATE USER justfly_user WITH PASSWORD '\';
ALTER ROLE justfly_user SET client_encoding TO 'utf8';
ALTER ROLE justfly_user SET default_transaction_isolation TO 'read committed';
ALTER ROLE justfly_user SET timezone TO 'Africa/Lagos';
GRANT ALL PRIVILEGES ON DATABASE justfly TO justfly_user;
EOF

echo -e "${GREEN}✅ Database created successfully${NC}"

# Setup Redis
echo -e "${YELLOW}📦 Configuring Redis...${NC}"
systemctl enable redis-server
systemctl start redis-server

# Setup firewall
echo -e "${YELLOW}🔥 Configuring firewall...${NC}"
ufw allow 22
ufw allow 80
ufw allow 443
ufw --force enable

# Create necessary directories
echo -e "${YELLOW}📁 Creating deployment directories...${NC}"
mkdir -p /var/www/justfly/logs
mkdir -p /var/www/justfly/backend/staticfiles
mkdir -p /var/www/justfly/backend/media
mkdir -p /var/www/justfly/backend/logs
mkdir -p /var/www/justfly/frontend/dist
mkdir -p /var/www/justfly/deployment/nginx
mkdir -p /var/www/justfly/deployment/supervisor
mkdir -p /var/www/justfly/deployment/scripts

# Set permissions
chown -R justfly:justfly /var/www/justfly

echo -e "${GREEN}======================================${NC}"
echo -e "${GREEN}✅ Server setup complete!${NC}"
echo -e "${GREEN}======================================${NC}"
echo ""
echo -e "Next steps:"
echo -e "1. Clone your repository: ${YELLOW}git clone https://github.com/yourusername/justfly-scraper.git /var/www/justfly${NC}"
echo -e "2. Switch to justfly user: ${YELLOW}su - justfly${NC}"
echo -e "3. Run deployment script: ${YELLOW}cd /var/www/justfly && ./deployment/scripts/deploy.sh${NC}"
echo -e "4. Setup SSL: ${YELLOW}certbot --nginx -d justfly.com.ng -d www.justfly.com.ng${NC}"
echo ""
echo -e "${GREEN}Happy flying! ✈️${NC}"