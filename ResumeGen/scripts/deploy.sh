#!/bin/bash

# Deployment script for AI-Powered Resume Generator
# This script handles deployment to production environment

set -e  # Exit on any error

echo "Starting deployment process..."

# Configuration
PROJECT_NAME="resume-generator"
DEPLOY_USER="deploy"
DEPLOY_HOST="your-server.com"
DEPLOY_PATH="/var/www/$PROJECT_NAME"
BACKUP_PATH="/var/backups/$PROJECT_NAME"
VENV_PATH="$DEPLOY_PATH/venv"
REPO_URL="https://github.com/your-username/$PROJECT_NAME.git"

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

# Check if we're on the main branch
if [ "$(git rev-parse --abbrev-ref HEAD)" != "main" ]; then
    print_error "You must be on the main branch to deploy"
    exit 1
fi

# Check if working directory is clean
if [ -n "$(git status --porcelain)" ]; then
    print_error "Working directory is not clean. Please commit or stash changes."
    exit 1
fi

# Pull latest changes
print_status "Pulling latest changes..."
git pull origin main

# Run tests
print_status "Running tests..."
python manage.py test
if [ $? -ne 0 ]; then
    print_error "Tests failed. Aborting deployment."
    exit 1
fi

# Create backup directory if it doesn't exist
print_status "Creating backup directory..."
ssh $DEPLOY_USER@$DEPLOY_HOST "mkdir -p $BACKUP_PATH"

# Backup current deployment
print_status "Backing up current deployment..."
BACKUP_NAME="backup-$(date +%Y%m%d-%H%M%S)"
ssh $DEPLOY_USER@$DEPLOY_HOST "cp -r $DEPLOY_PATH $BACKUP_PATH/$BACKUP_NAME"

# Create deployment directory if it doesn't exist
print_status "Creating deployment directory..."
ssh $DEPLOY_USER@$DEPLOY_HOST "mkdir -p $DEPLOY_PATH"

# Clone repository to server
print_status "Cloning repository to server..."
ssh $DEPLOY_USER@$DEPLOY_HOST "rm -rf $DEPLOY_PATH/repo && git clone $REPO_URL $DEPLOY_PATH/repo"

# Set up virtual environment
print_status "Setting up virtual environment..."
ssh $DEPLOY_USER@$DEPLOY_HOST "cd $DEPLOY_PATH && python3 -m venv venv || true"

# Install dependencies
print_status "Installing dependencies..."
ssh $DEPLOY_USER@$DEPLOY_HOST "cd $DEPLOY_PATH && source venv/bin/activate && pip install -r requirements.txt"

# Install production dependencies
print_status "Installing production dependencies..."
ssh $DEPLOY_USER@$DEPLOY_HOST "cd $DEPLOY_PATH && source venv/bin/activate && pip install gunicorn"

# Copy environment file
print_status "Copying environment file..."
scp .env.production $DEPLOY_USER@$DEPLOY_HOST:$DEPLOY_PATH/.env

# Run database migrations
print_status "Running database migrations..."
ssh $DEPLOY_USER@$DEPLOY_HOST "cd $DEPLOY_PATH && source venv/bin/activate && python manage.py migrate"

# Collect static files
print_status "Collecting static files..."
ssh $DEPLOY_USER@$DEPLOY_HOST "cd $DEPLOY_PATH && source venv/bin/activate && python manage.py collectstatic --noinput"

# Update service configuration
print_status "Updating service configuration..."
scp scripts/gunicorn.service $DEPLOY_USER@$DEPLOY_HOST:/etc/systemd/system/
scp scripts/nginx.conf $DEPLOY_USER@$DEPLOY_HOST:/etc/nginx/sites-available/$PROJECT_NAME

# Enable and restart services
print_status "Restarting services..."
ssh $DEPLOY_USER@$DEPLOY_HOST "
    sudo systemctl daemon-reload &&
    sudo systemctl enable gunicorn &&
    sudo systemctl restart gunicorn &&
    sudo systemctl enable nginx &&
    sudo systemctl restart nginx
"

# Health check
print_status "Performing health check..."
sleep 5
HTTP_STATUS=$(curl -s -o /dev/null -w "%{http_code}" https://$DEPLOY_HOST)
if [ "$HTTP_STATUS" = "200" ]; then
    print_status "Deployment successful! Application is responding with status $HTTP_STATUS"
else
    print_error "Health check failed! Application responded with status $HTTP_STATUS"
    print_warning "Rolling back to previous deployment..."
    ssh $DEPLOY_USER@$DEPLOY_HOST "rm -rf $DEPLOY_PATH && cp -r $BACKUP_PATH/$BACKUP_NAME $DEPLOY_PATH"
    ssh $DEPLOY_USER@$DEPLOY_HOST "sudo systemctl restart gunicorn nginx"
    print_warning "Rollback completed. Please check the logs and fix the issue."
    exit 1
fi

# Clean up old backups (keep last 5)
print_status "Cleaning up old backups..."
ssh $DEPLOY_USER@$DEPLOY_HOST "cd $BACKUP_PATH && ls -t | tail -n +6 | xargs -r rm -rf"

print_status "Deployment completed successfully!"
echo "Application is available at: https://$DEPLOY_HOST"