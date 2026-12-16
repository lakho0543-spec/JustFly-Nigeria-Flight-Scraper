#!/bin/bash

# JustFly Log Rotation Script
# Rotates and compresses old log files
# Run via cron daily

set -e

LOG_DIR="/var/www/justfly/logs"
BACKEND_LOG_DIR="/var/www/justfly/backend/logs"
RETENTION_DAYS=30
DATE=$(date +%Y%m%d)

# Log function
log() {
    echo "[$(date '+%Y-%m-%d %H:%M:%S')] $1"
}

log "Starting log rotation..."

# Rotate main scraper log
if [ -f "$LOG_DIR/scraper.log" ]; then
    log "Rotating scraper.log..."
    mv "$LOG_DIR/scraper.log" "$LOG_DIR/scraper_$DATE.log"
    gzip "$LOG_DIR/scraper_$DATE.log"
    touch "$LOG_DIR/scraper.log"
fi

# Rotate backend logs
if [ -d "$BACKEND_LOG_DIR" ]; then
    for log_file in "$BACKEND_LOG_DIR"/*.log; do
        if [ -f "$log_file" ]; then
            filename=$(basename "$log_file" .log)
            log "Rotating $filename.log..."
            mv "$log_file" "$BACKEND_LOG_DIR/${filename}_$DATE.log"
            gzip "$BACKEND_LOG_DIR/${filename}_$DATE.log"
            touch "$log_file"
        fi
    done
fi

# Rotate deployment logs
if [ -f "$LOG_DIR/deploy.log" ]; then
    log "Rotating deploy.log..."
    mv "$LOG_DIR/deploy.log" "$LOG_DIR/deploy_$DATE.log"
    gzip "$LOG_DIR/deploy_$DATE.log"
    touch "$LOG_DIR/deploy.log"
fi

# Clean up old logs (older than RETENTION_DAYS)
log "Cleaning up logs older than $RETENTION_DAYS days..."
find "$LOG_DIR" -type f -name "*.gz" -mtime +$RETENTION_DAYS -delete
find "$BACKEND_LOG_DIR" -type f -name "*.gz" -mtime +$RETENTION_DAYS -delete

# Calculate space saved
SPACE_SAVED=$(du -sh "$LOG_DIR" 2>/dev/null | cut -f1)
log "Current log directory size: $SPACE_SAVED"

log "✅ Log rotation completed"