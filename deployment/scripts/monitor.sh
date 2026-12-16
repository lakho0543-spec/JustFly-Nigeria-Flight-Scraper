#!/bin/bash

# JustFly Production Monitoring Script
# Run via cron every 5 minutes to check system health
# Usage: ./monitor.sh

# Configuration
ALERT_EMAIL="admin@justfly.com.ng"
DISK_THRESHOLD=90
CPU_THRESHOLD=80
MEMORY_THRESHOLD=90
LOG_FILE="/var/log/justfly/monitor.log"

# Colors
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m'

# Create log directory if not exists
mkdir -p /var/log/justfly

# Log function
log() {
    echo "[$(date '+%Y-%m-%d %H:%M:%S')] $1" | tee -a "$LOG_FILE"
}

# Send alert function
send_alert() {
    local subject="$1"
    local message="$2"
    echo "$message" | mail -s "JustFly Alert: $subject" "$ALERT_EMAIL"
    log "ALERT: $subject - $message"
}

log "Starting system monitor..."

# Check CPU usage
CPU_USAGE=$(top -bn1 | grep "Cpu(s)" | awk '{print $2}' | cut -d'%' -f1)
CPU_USAGE=${CPU_USAGE%.*}
log "CPU Usage: $CPU_USAGE%"

if [ "$CPU_USAGE" -gt "$CPU_THRESHOLD" ]; then
    send_alert "High CPU Usage" "CPU usage is at $CPU_USAGE%"
fi

# Check memory usage
MEMORY_USAGE=$(free | grep Mem | awk '{print $3/$2 * 100.0}' | cut -d'.' -f1)
log "Memory Usage: $MEMORY_USAGE%"

if [ "$MEMORY_USAGE" -gt "$MEMORY_THRESHOLD" ]; then
    send_alert "High Memory Usage" "Memory usage is at $MEMORY_USAGE%"
fi

# Check disk usage
DISK_USAGE=$(df -h / | awk 'NR==2 {print $5}' | cut -d'%' -f1)
log "Disk Usage: $DISK_USAGE%"

if [ "$DISK_USAGE" -gt "$DISK_THRESHOLD" ]; then
    send_alert "High Disk Usage" "Disk usage is at $DISK_USAGE%"
fi

# Check if services are running
SERVICES=("nginx" "postgresql" "redis-server" "supervisor")
for service in "${SERVICES[@]}"; do
    if systemctl is-active --quiet "$service"; then
        log "✅ $service is running"
    else
        send_alert "Service Down" "Service $service is not running"
        log "❌ $service is NOT running"
    fi
done

# Check Django app health
HEALTH_CHECK=$(curl -s -o /dev/null -w "%{http_code}" http://localhost/health)
if [ "$HEALTH_CHECK" == "200" ]; then
    log "✅ Django app is healthy"
else
    send_alert "Django App Down" "Health check returned $HEALTH_CHECK"
    log "❌ Django app health check failed: $HEALTH_CHECK"
fi

# Check SSL certificate expiry
EXPIRY_DATE=$(echo | openssl s_client -servername justfly.com.ng -connect justfly.com.ng:443 2>/dev/null | openssl x509 -noout -enddate | cut -d= -f2)
EXPIRY_EPOCH=$(date -d "$EXPIRY_DATE" +%s)
CURRENT_EPOCH=$(date +%s)
DAYS_LEFT=$(( ($EXPIRY_EPOCH - $CURRENT_EPOCH) / 86400 ))
log "SSL Expiry: $DAYS_LEFT days left"

if [ "$DAYS_LEFT" -lt 30 ]; then
    send_alert "SSL Certificate Expiring" "SSL certificate expires in $DAYS_LEFT days"
fi

log "Monitor check completed"