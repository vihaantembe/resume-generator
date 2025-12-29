#!/bin/bash

# Restore script for AI-Powered Resume Generator
# This script restores the application and database from a backup

set -e  # Exit on any error

# Configuration
PROJECT_NAME="resume-generator"
DEPLOY_USER="deploy"
DEPLOY_HOST="your-server.com"
DEPLOY_PATH="/var/www/$PROJECT_NAME"
BACKUP_PATH="/var/backups/$PROJECT_NAME"
DB_NAME="resume_generator"
DB_USER="postgres"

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

# Check if backup timestamp is provided
if [ -z "$1" ]; then
    print_error "Please provide a backup timestamp."
    echo "Usage: ./restore.sh <timestamp>"
    echo "Example: ./restore.sh 20231201-120000"
    exit 1
fi

TIMESTAMP=$1

# Check if backup files exist
print_status "Checking backup files..."
if ! ssh $DEPLOY_USER@$DEPLOY_HOST "test -f $BACKUP_PATH/app-$TIMESTAMP.tar.gz"; then
    print_error "Application backup file not found: app-$TIMESTAMP.tar.gz"
    exit 1
fi

if ! ssh $DEPLOY_USER@$DEPLOY_HOST "test -f $BACKUP_PATH/db-$TIMESTAMP.sql.gz"; then
    print_error "Database backup file not found: db-$TIMESTAMP.sql.gz"
    exit 1
fi

# Display backup information
print_status "Backup information:"
ssh $DEPLOY_USER@$DEPLOY_HOST "cat $BACKUP_PATH/manifest-$TIMESTAMP.txt 2>/dev/null || echo 'Manifest file not found'"

# Confirm restoration
print_warning "This will replace the current application and database with the backup from $TIMESTAMP"
read -p "Are you sure you want to continue? (y/N): " -n 1 -r
echo
if [[ ! $REPLY =~ ^[Yy]$ ]]; then
    print_status "Restoration cancelled."
    exit 0
fi

# Stop services
print_status "Stopping services..."
ssh $DEPLOY_USER@$DEPLOY_HOST "sudo systemctl stop gunicorn nginx"

# Create current backup before restoration
print_status "Creating backup of current state..."
CURRENT_TIMESTAMP=$(date +%Y%m%d-%H%M%S)
ssh $DEPLOY_USER@$DEPLOY_HOST "tar -czf $BACKUP_PATH/pre-restore-$CURRENT_TIMESTAMP.tar.gz -C $DEPLOY_PATH ."
ssh $DEPLOY_USER@$DEPLOY_HOST "pg_dump -h localhost -U $DB_USER -d $DB_NAME | gzip > $BACKUP_PATH/pre-restore-db-$CURRENT_TIMESTAMP.sql.gz"

# Restore application files
print_status "Restoring application files..."
ssh $DEPLOY_USER@$DEPLOY_HOST "rm -rf $DEPLOY_PATH && mkdir -p $DEPLOY_PATH"
ssh $DEPLOY_USER@$DEPLOY_HOST "tar -xzf $BACKUP_PATH/app-$TIMESTAMP.tar.gz -C $DEPLOY_PATH"

# Restore media files (if they exist)
if ssh $DEPLOY_USER@$DEPLOY_HOST "test -f $BACKUP_PATH/media-$TIMESTAMP.tar.gz"; then
    print_status "Restoring media files..."
    ssh $DEPLOY_USER@$DEPLOY_HOST "tar -xzf $BACKUP_PATH/media-$TIMESTAMP.tar.gz -C $DEPLOY_PATH"
fi

# Restore database
print_status "Restoring database..."
ssh $DEPLOY_USER@$DEPLOY_HOST "dropdb -h localhost -U $DB_USER $DB_NAME && createdb -h localhost -U $DB_USER $DB_NAME"
ssh $DEPLOY_USER@$DEPLOY_HOST "gunzip -c $BACKUP_PATH/db-$TIMESTAMP.sql.gz | psql -h localhost -U $DB_USER $DB_NAME"

# Set up virtual environment
print_status "Setting up virtual environment..."
ssh $DEPLOY_USER@$DEPLOY_HOST "cd $DEPLOY_PATH && python3 -m venv venv || true"
ssh $DEPLOY_USER@$DEPLOY_HOST "cd $DEPLOY_PATH && source venv/bin/activate && pip install -r requirements.txt"
ssh $DEPLOY_USER@$DEPLOY_HOST "cd $DEPLOY_PATH && source venv/bin/activate && pip install gunicorn"

# Run database migrations
print_status "Running database migrations..."
ssh $DEPLOY_USER@$DEPLOY_HOST "cd $DEPLOY_PATH && source venv/bin/activate && python manage.py migrate"

# Collect static files
print_status "Collecting static files..."
ssh $DEPLOY_USER@$DEPLOY_HOST "cd $DEPLOY_PATH && source venv/bin/activate && python manage.py collectstatic --noinput"

# Start services
print_status "Starting services..."
ssh $DEPLOY_USER@$DEPLOY_HOST "sudo systemctl start gunicorn nginx"

# Health check
print_status "Performing health check..."
sleep 10
HTTP_STATUS=$(curl -s -o /dev/null -w "%{http_code}" https://$DEPLOY_HOST)
if [ "$HTTP_STATUS" = "200" ]; then
    print_status "Restoration successful! Application is responding with status $HTTP_STATUS"
else
    print_error "Health check failed! Application responded with status $HTTP_STATUS"
    print_warning "You may need to manually troubleshoot the issue."
    exit 1
fi

print_status "Restoration completed successfully!"
echo "Application has been restored to state from $TIMESTAMP"
echo "A backup of the previous state was created as pre-restore-$CURRENT_TIMESTAMP"