# Troubleshooting Guide

This guide provides solutions to common issues you might encounter while using or developing the AI-Powered Resume Generator.

## Installation Issues

### ModuleNotFoundError: No module named 'django'

**Problem**: Django is not installed or not in the current environment.

**Solution**:
1. Make sure you've activated your virtual environment:
   ```bash
   # On Windows
   venv\Scripts\activate
   # On macOS/Linux
   source venv/bin/activate
   ```
2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

### Database Migration Errors

**Problem**: Database migrations fail with errors.

**Solution**:
1. Delete the database file (if using SQLite):
   ```bash
   rm db.sqlite3
   ```
2. Delete migration files (keep `__init__.py`):
   ```bash
   rm resume_generator/migrations/0*.py
   ```
3. Recreate migrations:
   ```bash
   python manage.py makemigrations
   python manage.py migrate
   ```

### Static Files Not Loading

**Problem**: CSS, JavaScript, or images are not loading.

**Solution**:
1. Run collectstatic:
   ```bash
   python manage.py collectstatic
   ```
2. Ensure `DEBUG=True` in your `.env` file for development
3. Check that `STATIC_URL` is correctly set in settings.py

## Runtime Issues

### 502 Bad Gateway Error

**Problem**: Application returns 502 error in production.

**Solution**:
1. Check if Gunicorn is running:
   ```bash
   ps aux | grep gunicorn
   ```
2. Restart Gunicorn:
   ```bash
   sudo systemctl restart gunicorn
   ```
3. Check Gunicorn logs:
   ```bash
   sudo journalctl -u gunicorn
   ```

### Database Connection Errors

**Problem**: Application cannot connect to the database.

**Solution**:
1. Verify database credentials in `.env` file
2. Check if database server is running:
   ```bash
   # PostgreSQL
   sudo systemctl status postgresql
   # MySQL
   sudo systemctl status mysql
   ```
3. Test database connection:
   ```bash
   python manage.py dbshell
   ```

### AI Service Not Working

**Problem**: AI-powered features are not working.

**Solution**:
1. Verify `GEMINI_API_KEY` is set in `.env` file
2. Check if the API key is valid:
   ```python
   from resume_generator.services.ai_service import AIService
   ai_service = AIService()
   result = ai_service.test_connection()
   print(result)
   ```
3. Check network connectivity to the API endpoint

## Performance Issues

### Slow Page Loading

**Problem**: Pages take more than 2 seconds to load.

**Solution**:
1. Run performance tests:
   ```bash
   python manage.py test tests.performance
   ```
2. Check database queries:
   ```bash
   python manage.py shell
   from django.db import connection
   print(connection.queries)
   ```
3. Optimize database queries with `select_related` and `prefetch_related`
4. Enable caching in settings.py

### Memory Usage High

**Problem**: Application uses too much memory.

**Solution**:
1. Check for memory leaks in custom code
2. Limit query results with pagination
3. Use Django's `iterator()` for large querysets
4. Monitor memory usage:
   ```bash
   python manage.py shell
   import psutil
   print(psutil.virtual_memory())
   ```

## Chat Interface Issues

### Chatbot Not Responding

**Problem**: Chat interface is not responding to messages.

**Solution**:
1. Check JavaScript console for errors
2. Verify WebSocket connections if applicable
3. Check chat service logs:
   ```bash
   python manage.py shell
   from resume_generator.services.chat_service import ChatService
   service = ChatService()
   # Test the service
   ```

### Conversation History Not Saving

**Problem**: Chat conversation history is not being saved.

**Solution**:
1. Check if the Conversation model is properly defined
2. Verify database migrations are up to date
3. Check for errors in chat_service.py

## Export Issues

### PDF Generation Fails

**Problem**: PDF export is not working.

**Solution**:
1. Verify ReportLab is installed:
   ```bash
   pip install reportlab
   ```
2. Check export service logs for errors
3. Test PDF generation manually:
   ```python
   from resume_generator.services.export_service import ExportService
   service = ExportService()
   service.generate_pdf(resume)
   ```

### Word Document Export Fails

**Problem**: Word document export is not working.

**Solution**:
1. Verify python-docx is installed:
   ```bash
   pip install python-docx
   ```
2. Check export service logs for errors
3. Test Word generation manually:
   ```python
   from resume_generator.services.export_service import ExportService
   service = ExportService()
   service.generate_word(resume)
   ```

## Template Issues

### Templates Not Applying

**Problem**: Selected template is not being applied to the resume.

**Solution**:
1. Check if template files exist in the correct location
2. Verify template service is working:
   ```python
   from resume_generator.services.template_service import TemplateService
   service = TemplateService()
   service.apply_template(resume, template_id)
   ```
3. Check template rendering logs

### Template Preview Not Working

**Problem**: Template preview is not showing correctly.

**Solution**:
1. Check template thumbnail images exist
2. Verify template preview JavaScript is working
3. Check browser console for JavaScript errors

## Authentication Issues

### Login Fails

**Problem**: Users cannot log in with correct credentials.

**Solution**:
1. Check if user account exists:
   ```bash
   python manage.py shell
   from django.contrib.auth.models import User
   User.objects.get(username='your_username')
   ```
2. Verify password is correct:
   ```bash
   python manage.py shell
   from django.contrib.auth import authenticate
   user = authenticate(username='username', password='password')
   print(user)
   ```
3. Check session settings in settings.py

### Registration Fails

**Problem**: New user registration is not working.

**Solution**:
1. Check registration form validation
2. Verify user creation logic
3. Check for email configuration issues if email verification is required

## Development Environment Issues

### Tests Not Running

**Problem**: Django tests are failing to run.

**Solution**:
1. Check test configuration in pytest.ini
2. Verify test database settings
3. Check for syntax errors in test files
4. Run tests with verbose output:
   ```bash
   python manage.py test --verbosity=2
   ```

### Linting Errors

**Problem**: Code linting fails with errors.

**Solution**:
1. Run Black to fix formatting:
   ```bash
   black .
   ```
2. Run Flake8 to check for issues:
   ```bash
   flake8 .
   ```
3. Fix any remaining issues manually

## Deployment Issues

### Application Not Starting

**Problem**: Deployed application fails to start.

**Solution**:
1. Check environment variables are set correctly
2. Verify all dependencies are installed
3. Check application logs for specific error messages
4. Test with Django's development server first

### Database Migration Fails in Production

**Problem**: Database migrations fail in production.

**Solution**:
1. Create database backup before migrating
2. Check for migration conflicts
3. Run migrations one by one to identify the issue:
   ```bash
   python manage.py migrate app_name migration_name
   ```

## Getting Help

If you're still experiencing issues after trying these solutions:

1. Check the Django documentation: https://docs.djangoproject.com/
2. Search Stack Overflow with specific error messages
3. Check the project's GitHub issues page
4. Contact the development team with:
   - Detailed description of the issue
   - Steps to reproduce
   - Error messages and logs
   - Your environment details (OS, Python version, etc.)

## Reporting Bugs

When reporting bugs, please include:

1. Your operating system and browser
2. Python and Django versions
3. Steps to reproduce the issue
4. Expected vs. actual behavior
5. Any error messages or screenshots
6. Relevant code snippets

## FAQ

### Q: How do I reset my admin password?
A: Run `python manage.py changepassword admin_username`

### Q: How do I clear all data and start fresh?
A: Delete the database file and run migrations again

### Q: How do I update the application?
A: Pull the latest code, install dependencies, and run migrations

### Q: How do I backup my data?
A: Use your database's backup tools (pg_dump for PostgreSQL, mysqldump for MySQL)

### Q: How do I add a new template?
A: Create the template files and add a record to the Template model