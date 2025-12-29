#!/bin/bash

# Backup script for AI-Powered Resume Generator
# This script creates backups of the application and database

set -e  # Exit on any error

# Configuration
PROJECT_NAME="resume-generator"
DEPLOY_USER="deploy"
DEPLOY_HOST="your-server.com"
DEPLOY_PATH="/var/www/$PROJECT_NAME"
BACKUP_PATH="/var/backups/$PROJECT_NAME"
DB_NAME="resume_generator"
DB_USER="postgres"
RETENTION_DAYS=30

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Function to print colored output
print_status() {
    echo -e "${GREEN}[INFO]${NC} $1"
}

print_warning() {
    echo -e "${YELLOW}[WARNING]${NC} $1"
}

print_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

# Create backup directory if it doesn't exist
print_status "Creating backup directory..."
ssh $DEPLOY_USER@$DEPLOY_HOST "mkdir -p $BACKUP_PATH"

# Generate timestamp for backup files
TIMESTAMP=$(date +%Y%m%d-%H%M%S)

# Backup application files
print_status "Backing up application files..."
ssh $DEPLOY_USER@$DEPLOY_HOST "tar -czf $BACKUP_PATH/app-$TIMESTAMP.tar.gz -C $DEPLOY_PATH ."

# Backup database
print_status "Backing up database..."
ssh $DEPLOY_USER@$DEPLOY_HOST "pg_dump -h localhost -U $DB_USER -d $DB_NAME | gzip > $BACKUP_PATH/db-$TIMESTAMP.sql.gz"

# Backup media files (if they exist)
print_status "Backing up media files..."
ssh $DEPLOY_USER@$DEPLOY_HOST "if [ -d $DEPLOY_PATH/media ]; then tar -czf $BACKUP_PATH/media-$TIMESTAMP.tar.gz -C $DEPLOY_PATH media; fi"

# Create backup manifest
print_status "Creating backup manifest..."
ssh $DEPLOY_USER@$DEPLOY_HOST "cat > $BACKUP_PATH/manifest-$TIMESTAMP.txt << EOF
Backup created: $(date)
Application: $PROJECT_NAME
Server: $DEPLOY_HOST
Files:
- app-$TIMESTAMP.tar.gz (Application files)
- db-$TIMESTAMP.sql.gz (Database)
- media-$TIMESTAMP.tar.gz (Media files, if present)
EOF"

# Clean up old backups
print_status "Cleaning up old backups (older than $RETENTION_DAYS days)..."
ssh $DEPLOY_USER@$DEPLOY_HOST "find $BACKUP_PATH -name '*tar.gz' -mtime +$RETENTION_DAYS -delete"
ssh $DEPLOY_USER@$DEPLOY_HOST "find $BACKUP_PATH -name '*.sql.gz' -mtime +$RETENTION_DAYS -delete"
ssh $DEPLOY_USER@$DEPLOY_HOST "find $BACKUP_PATH -name 'manifest-*.txt' -mtime +$RETENTION_DAYS -delete"

# Display backup summary
print_status "Backup completed successfully!"
echo "Backup files created:"
echo "- app-$TIMESTAMP.tar.gz (Application files)"
echo "- db-$TIMESTAMP.sql.gz (Database)"
if ssh $DEPLOY_USER@$DEPLOY_HOST "test -f $BACKUP_PATH/media-$TIMESTAMP.tar.gz"; then
    echo "- media-$TIMESTAMP.tar.gz (Media files)"
fi
echo "- manifest-$TIMESTAMP.txt (Backup information)"
echo ""
echo "Backups are stored in: $BACKUP_PATH"
echo "Old backups will be automatically deleted after $RETENTION_DAYS days."