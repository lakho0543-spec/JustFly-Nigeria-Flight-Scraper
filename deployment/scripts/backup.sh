#!/bin/bash

# JustFly Automated Backup Script
# Run daily via cron to backup database and files
# Usage: ./backup.sh

set -e

echo "======================================"
echo "💾 JustFly Backup Script"
echo "======================================"

# Configuration
BACKUP_DIR="/var/backups/justfly"
PROJECT_DIR="/var/www/justfly"
DB_NAME="justfly"
DB_USER="justfly_user"
DB_PASS="${DB_PASS}"
DATE=$(date +%Y%m%d_%H%M%S)
RETENTION_DAYS=30

# Create backup directories
mkdir -p $BACKUP_DIR/{database,media,logs,frontend}

# Log function
log() {
    echo "[$(date '+%Y-%m-%d %H:%M:%S')] $1" | tee -a "$BACKUP_DIR/logs/backup_$DATE.log"
}

log "Starting backup..."

# Database backup
log "📦 Backing up database..."
DB_BACKUP_FILE="$BACKUP_DIR/database/justfly_$DATE.sql.gz"
PGPASSWORD="$DB_PASS" pg_dump -U $DB_USER -h localhost $DB_NAME | gzip > $DB_BACKUP_FILE

if [ $? -eq 0 ]; then
    log "✅ Database backup created: $(du -h $DB_BACKUP_FILE | cut -f1)"
    # Create latest symlink
    ln -sf $DB_BACKUP_FILE $BACKUP_DIR/database/justfly_latest.sql.gz
else
    log "❌ Database backup failed"
    exit 1
fi

# Media files backup
log "📦 Backing up media files..."
MEDIA_BACKUP_FILE="$BACKUP_DIR/media/media_$DATE.tar.gz"
tar -czf $MEDIA_BACKUP_FILE -C $PROJECT_DIR/backend media 2>/dev/null || true

if [ -f $MEDIA_BACKUP_FILE ]; then
    log "✅ Media backup created: $(du -h $MEDIA_BACKUP_FILE | cut -f1)"
    ln -sf $MEDIA_BACKUP_FILE $BACKUP_DIR/media/media_latest.tar.gz
fi

# Frontend build backup
log "📦 Backing up frontend build..."
FRONTEND_BACKUP_FILE="$BACKUP_DIR/frontend/frontend_$DATE.tar.gz"
tar -czf $FRONTEND_BACKUP_FILE -C $PROJECT_DIR/frontend dist 2>/dev/null || true

if [ -f $FRONTEND_BACKUP_FILE ]; then
    log "✅ Frontend backup created: $(du -h $FRONTEND_BACKUP_FILE | cut -f1)"
    ln -sf $FRONTEND_BACKUP_FILE $BACKUP_DIR/frontend/frontend_latest.tar.gz
fi

# Configuration backup
log "📦 Backing up configuration files..."
CONFIG_BACKUP_FILE="$BACKUP_DIR/config_$DATE.tar.gz"
tar -czf $CONFIG_BACKUP_FILE \
    -C $PROJECT_DIR/backend .env \
    -C /etc/nginx/sites-available justfly.conf \
    -C /etc/supervisor/conf.d justfly.conf 2>/dev/null || true

log "✅ Config backup created"

# Cleanup old backups
log "🧹 Cleaning up backups older than $RETENTION_DAYS days..."
find $BACKUP_DIR/database -type f -name "*.sql.gz" -mtime +$RETENTION_DAYS -delete
find $BACKUP_DIR/media -type f -name "*.tar.gz" -mtime +$RETENTION_DAYS -delete
find $BACKUP_DIR/frontend -type f -name "*.tar.gz" -mtime +$RETENTION_DAYS -delete
find $BACKUP_DIR/logs -type f -name "*.log" -mtime +$RETENTION_DAYS -delete

# Calculate total backup size
TOTAL_SIZE=$(du -sh $BACKUP_DIR | cut -f1)

log "======================================"
log "✅ Backup completed successfully!"
log "   Total backup size: $TOTAL_SIZE"
log "   Backup location: $BACKUP_DIR"
log "======================================"

# Optional: Sync to remote backup location (uncomment if needed)
# rsync -avz $BACKUP_DIR/ user@backup-server:/backups/justfly/

echo ""
echo -e "\033[0;32mBackup Summary:\033[0m"
echo "  Date: $DATE"
echo "  Size: $TOTAL_SIZE"
echo "  Location: $BACKUP_DIR"