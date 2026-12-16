#!/bin/bash

# JustFly Restore Script
# Restores from backups
# Usage: ./restore.sh [database|media|full] [backup_date]

set -e

echo "======================================"
echo "🔄 JustFly Restore Script"
echo "======================================"

# Colors
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m'

# Configuration
BACKUP_DIR="/var/backups/justfly"
PROJECT_DIR="/var/www/justfly"
DB_NAME="justfly"
DB_USER="justfly_user"
DB_PASS="${DB_PASS}"

# Check arguments
if [ $# -lt 1 ]; then
    echo -e "${RED}Usage: $0 [database|media|full] [backup_date]${NC}"
    echo -e "  backup_date format: YYYYMMDD (e.g., 20260219)"
    exit 1
fi

RESTORE_TYPE=$1
BACKUP_DATE=$2

log() {
    echo "[$(date '+%Y-%m-%d %H:%M:%S')] $1"
}

# Confirm destructive action
echo -e "${YELLOW}WARNING: This will overwrite current data!${NC}"
read -p "Are you sure you want to continue? (y/N) " -n 1 -r
echo
if [[ ! $REPLY =~ ^[Yy]$ ]]; then
    log "Restore cancelled"
    exit 0
fi

# Database restore
if [[ "$RESTORE_TYPE" == "database" || "$RESTORE_TYPE" == "full" ]]; then
    log "🔄 Restoring database..."
    
    if [ -z "$BACKUP_DATE" ]; then
        DB_BACKUP_FILE="$BACKUP_DIR/database/justfly_latest.sql.gz"
    else
        DB_BACKUP_FILE="$BACKUP_DIR/database/justfly_${BACKUP_DATE}*.sql.gz"
    fi
    
    if [ ! -f $DB_BACKUP_FILE ]; then
        log "${RED}Database backup file not found: $DB_BACKUP_FILE${NC}"
        exit 1
    fi
    
    # Drop and recreate database
    sudo -u postgres psql -c "DROP DATABASE IF EXISTS ${DB_NAME}_temp;"
    sudo -u postgres psql -c "CREATE DATABASE ${DB_NAME}_temp;"
    
    # Restore from backup
    gunzip -c $DB_BACKUP_FILE | sudo -u postgres psql ${DB_NAME}_temp
    
    if [ $? -eq 0 ]; then
        # Swap databases
        sudo -u postgres psql -c "DROP DATABASE IF EXISTS $DB_NAME;"
        sudo -u postgres psql -c "ALTER DATABASE ${DB_NAME}_temp RENAME TO $DB_NAME;"
        log "✅ Database restored successfully"
    else
        log "❌ Database restore failed"
        sudo -u postgres psql -c "DROP DATABASE IF EXISTS ${DB_NAME}_temp;"
        exit 1
    fi
fi

# Media restore
if [[ "$RESTORE_TYPE" == "media" || "$RESTORE_TYPE" == "full" ]]; then
    log "🔄 Restoring media files..."
    
    if [ -z "$BACKUP_DATE" ]; then
        MEDIA_BACKUP_FILE="$BACKUP_DIR/media/media_latest.tar.gz"
    else
        MEDIA_BACKUP_FILE="$BACKUP_DIR/media/media_${BACKUP_DATE}*.tar.gz"
    fi
    
    if [ ! -f $MEDIA_BACKUP_FILE ]; then
        log "${RED}Media backup file not found: $MEDIA_BACKUP_FILE${NC}"
        exit 1
    fi
    
    # Backup current media
    if [ -d "$PROJECT_DIR/backend/media" ]; then
        mv "$PROJECT_DIR/backend/media" "$PROJECT_DIR/backend/media_backup_$(date +%s)"
    fi
    
    # Restore media
    mkdir -p "$PROJECT_DIR/backend/media"
    tar -xzf $MEDIA_BACKUP_FILE -C "$PROJECT_DIR/backend"
    log "✅ Media restored successfully"
fi

# Restart services
log "🔄 Restarting services..."
sudo supervisorctl restart justfly

log "======================================"
log "✅ Restore completed successfully!"
log "======================================"