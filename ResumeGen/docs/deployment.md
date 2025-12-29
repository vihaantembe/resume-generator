# Deployment Guide

This guide provides instructions for deploying the AI-Powered Resume Generator application to production environments.

## Deployment Options

### 1. Heroku

#### Prerequisites

- Heroku CLI installed
- Heroku account
- Git repository

#### Steps

1. Login to Heroku:
   ```bash
   heroku login
   ```

2. Create a new Heroku app:
   ```bash
   heroku create your-app-name
   ```

3. Add PostgreSQL addon:
   ```bash
   heroku addons:create heroku-postgresql:hobby-dev
   ```

4. Set environment variables:
   ```bash
   heroku config:set DEBUG=False
   heroku config:set SECRET_KEY=your-secret-key
   heroku config:set GEMINI_API_KEY=your-gemini-api-key
   heroku config:set ALLOWED_HOSTS=your-app-name.herokuapp.com
   ```

5. Create a Procfile:
   ```
   web: gunicorn resume_generator.wsgi:application --bind 0.0.0.0:$PORT
   ```

6. Deploy to Heroku:
   ```bash
   git push heroku main
   ```

7. Run migrations:
   ```bash
   heroku run python manage.py migrate
   ```

8. Create a superuser:
   ```bash
   heroku run python manage.py createsuperuser
   ```

9. Load initial data:
   ```bash
   heroku run python manage.py loaddata resume_generator/fixtures/default_templates.json
   ```

### 2. DigitalOcean

#### Prerequisites

- DigitalOcean account
- Domain name (optional)

#### Steps

1. Create a Django Droplet:
   - Choose Django on Ubuntu in the Marketplace
   - Select your plan and region
   - Create the Droplet

2. SSH into the Droplet:
   ```bash
   ssh root@your-droplet-ip
   ```

3. Clone your repository:
   ```bash
   git clone https://github.com/your-username/resume-generator.git
   cd resume-generator
   ```

4. Set up the environment:
   ```bash
   python3 -m venv venv
   source venv/bin/activate
   pip install -r requirements.txt
   ```

5. Configure environment variables:
   ```bash
   nano .env
   ```

6. Set up PostgreSQL:
   ```bash
   sudo -u postgres createdb resume_generator
   ```

7. Run migrations:
   ```bash
   python manage.py migrate
   ```

8. Configure Nginx:
   ```bash
   sudo nano /etc/nginx/sites-available/resume_generator
   ```

9. Configure Gunicorn:
   ```bash
   sudo nano /etc/systemd/system/gunicorn.service
   ```

10. Start services:
    ```bash
    sudo systemctl start gunicorn
    sudo systemctl enable gunicorn
    sudo systemctl restart nginx
    ```

### 3. AWS

#### Prerequisites

- AWS account
- AWS CLI installed

#### Steps

1. Create an EC2 instance:
   - Choose Ubuntu Server
   - Select instance type (t2.micro for testing)
   - Configure security groups (HTTP, HTTPS, SSH)

2. Connect to the instance:
   ```bash
   ssh -i your-key.pem ubuntu@your-ec2-ip
   ```

3. Install dependencies:
   ```bash
   sudo apt update
   sudo apt install python3-pip python3-venv nginx postgresql postgresql-contrib
   ```

4. Set up the application:
   ```bash
   git clone https://github.com/your-username/resume-generator.git
   cd resume-generator
   python3 -m venv venv
   source venv/bin/activate
   pip install -r requirements.txt
   ```

5. Configure PostgreSQL:
   ```bash
   sudo -u postgres createdb resume_generator
   ```

6. Configure environment variables:
   ```bash
   nano .env
   ```

7. Run migrations:
   ```bash
   python manage.py migrate
   ```

8. Configure Gunicorn and Nginx as described in the DigitalOcean section

### 4. Docker

#### Prerequisites

- Docker installed
- Docker Compose installed

#### Steps

1. Create a Dockerfile:
   ```dockerfile
   FROM python:3.9-slim

   WORKDIR /app

   COPY requirements.txt .
   RUN pip install -r requirements.txt

   COPY . .

   RUN python manage.py collectstatic --noinput

   EXPOSE 8000

   CMD ["gunicorn", "--bind", "0.0.0.0:8000", "resume_generator.wsgi:application"]
   ```

2. Create a docker-compose.yml:
   ```yaml
   version: '3.8'

   services:
     db:
       image: postgres:13
       environment:
         POSTGRES_DB: resume_generator
         POSTGRES_USER: postgres
         POSTGRES_PASSWORD: password
       volumes:
         - postgres_data:/var/lib/postgresql/data/

     web:
       build: .
       command: gunicorn --bind 0.0.0.0:8000 resume_generator.wsgi:application
       volumes:
         - .:/app
       ports:
         - "8000:8000"
       depends_on:
         - db
       environment:
         - DEBUG=False
         - DATABASE_URL=postgresql://postgres:password@db:5432/resume_generator

   volumes:
     postgres_data:
   ```

3. Build and run:
   ```bash
   docker-compose up -d --build
   ```

4. Run migrations:
   ```bash
   docker-compose exec web python manage.py migrate
   ```

## Environment Configuration

### Required Environment Variables

```
DEBUG=False
SECRET_KEY=your-secret-key
DATABASE_URL=your-database-url
GEMINI_API_KEY=your-gemini-api-key
ALLOWED_HOSTS=your-domain.com,www.your-domain.com
```

### Optional Environment Variables

```
EMAIL_HOST=smtp.gmail.com
EMAIL_PORT=587
EMAIL_HOST_USER=your-email@gmail.com
EMAIL_HOST_PASSWORD=your-app-password
DEFAULT_FROM_EMAIL=your-email@gmail.com
```

## Security Considerations

1. **HTTPS**: Always use HTTPS in production
2. **Environment Variables**: Never commit secrets to version control
3. **Database Security**: Use strong database passwords
4. **Firewall**: Configure firewall rules properly
5. **Updates**: Keep dependencies updated
6. **Backups**: Set up regular database backups

## Monitoring and Logging

### Logging Configuration

Add to settings.py:

```python
LOGGING = {
    'version': 1,
    'disable_existing_loggers': False,
    'handlers': {
        'file': {
            'level': 'INFO',
            'class': 'logging.FileHandler',
            'filename': '/var/log/resume_generator/app.log',
        },
    },
    'loggers': {
        'django': {
            'handlers': ['file'],
            'level': 'INFO',
            'propagate': True,
        },
    },
}
```

### Monitoring Tools

- Sentry for error tracking
- New Relic for application monitoring
- Prometheus and Grafana for metrics

## Performance Optimization

1. **Database Optimization**
   - Use connection pooling
   - Optimize queries
   - Add database indexes

2. **Caching**
   - Redis for session storage
   - Memcached for page caching

3. **Static Files**
   - Use CDN for static assets
   - Enable gzip compression

4. **Web Server**
   - Use Nginx as reverse proxy
   - Enable HTTP/2

## Scaling Considerations

1. **Horizontal Scaling**
   - Load balancer configuration
   - Multiple web servers

2. **Database Scaling**
   - Read replicas
   - Database sharding

3. **Microservices**
   - Separate AI service
   - Separate export service

## Backup and Recovery

### Database Backups

```bash
# PostgreSQL backup
pg_dump -h localhost -U postgres resume_generator > backup.sql

# Restore database
psql -h localhost -U postgres resume_generator < backup.sql
```

### Automated Backups

Set up cron jobs for regular backups:

```bash
# Daily backup at 2 AM
0 2 * * * pg_dump -h localhost -U postgres resume_generator > /backups/backup_$(date +\%Y\%m\%d).sql
```

## Troubleshooting

### Common Issues

1. **502 Bad Gateway**
   - Check if Gunicorn is running
   - Verify Nginx configuration

2. **Database Connection Errors**
   - Check database credentials
   - Verify database is running

3. **Static Files Not Loading**
   - Run collectstatic
   - Check static file configuration

### Debugging in Production

1. Check application logs
2. Use Django Debug Toolbar (development only)
3. Monitor system resources
4. Test database connectivity

## Maintenance

### Regular Tasks

1. Update dependencies
2. Apply security patches
3. Monitor disk space
4. Check error logs
5. Test backup recovery

### Update Process

1. Create database backup
2. Update code
3. Run migrations
4. Restart services
5. Verify functionality

## Resources

- [Django Deployment Checklist](https://docs.djangoproject.com/en/stable/howto/deployment/checklist/)
- [Heroku Django Deployment](https://devcenter.heroku.com/articles/getting-started-with-django)
- [DigitalOcean Django Tutorial](https://www.digitalocean.com/community/tutorials/how-to-set-up-django-with-postgres-nginx-and-gunicorn-on-ubuntu-20-04)
- [AWS Django Deployment](https://docs.aws.amazon.com/quickstart/latest/django/deployment.html)