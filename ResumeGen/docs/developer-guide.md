# Developer Guide

This guide is for developers who want to contribute to or extend the AI-Powered Resume Generator application.

## Project Structure

```
resume-generator/
├── resume_generator/          # Main Django application
│   ├── models.py             # Database models
│   ├── views.py              # View controllers
│   ├── forms.py              # Django forms
│   ├── urls.py               # URL routing
│   ├── services/             # Business logic services
│   │   ├── ai_service.py     # AI integration
│   │   ├── chat_service.py   # Chat functionality
│   │   ├── export_service.py # Export functionality
│   │   └── template_service.py # Template management
│   ├── utils/                # Utility functions
│   │   ├── decorators.py     # Custom decorators
│   │   ├── helpers.py        # Helper functions
│   │   └── validators.py     # Custom validators
│   ├── templates/            # HTML templates
│   └── migrations/           # Database migrations
├── static/                   # Static files (CSS, JS, images)
│   ├── css/
│   ├── js/
│   └── images/
├── tests/                    # Test suite
│   ├── unit/                # Unit tests
│   ├── integration/         # Integration tests
│   ├── contract/            # Contract tests
│   ├── performance/         # Performance tests
│   └── accessibility/       # Accessibility tests
├── docs/                     # Documentation
└── specs/                    # Project specifications
```

## Development Setup

### Prerequisites

- Python 3.8+
- Django 4.0+
- Git
- Virtual environment tool (venv or virtualenv)

### Setting Up the Development Environment

1. Clone the repository:
   ```bash
   git clone https://github.com/your-username/resume-generator.git
   cd resume-generator
   ```

2. Create and activate a virtual environment:
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   pip install -r requirements-dev.txt  # Development dependencies
   ```

4. Set up environment variables:
   ```bash
   cp .env.example .env
   # Edit .env with your configuration
   ```

5. Set up the database:
   ```bash
   python manage.py makemigrations
   python manage.py migrate
   python manage.py loaddata resume_generator/fixtures/default_templates.json
   ```

6. Create a superuser:
   ```bash
   python manage.py createsuperuser
   ```

7. Run the development server:
   ```bash
   python manage.py runserver
   ```

## Code Style and Standards

### Python Code Style

We follow PEP 8 with some additional conventions:

- Use Black for code formatting
- Use Flake8 for linting
- Maximum line length: 88 characters
- Use type hints where appropriate

### JavaScript Code Style

- Use ES6+ features
- Use ESLint for linting
- Use Prettier for formatting
- Follow Airbnb style guide

### CSS Code Style

- Use BEM methodology for class naming
- Use SCSS for preprocessing
- Follow mobile-first responsive design

## Running Tests

### Running All Tests

```bash
python manage.py test
```

### Running Specific Test Categories

```bash
# Unit tests only
python manage.py test tests.unit

# Integration tests only
python manage.py test tests.integration

# Performance tests
python manage.py test tests.performance

# Accessibility tests
python manage.py test tests.accessibility
```

### Test Coverage

```bash
coverage run --source='.' manage.py test
coverage report
coverage html  # Generates HTML report
```

## Database Models

### Core Models

1. **User**: Django's built-in User model with additional profile information
2. **Resume**: Main resume entity
3. **Template**: Resume templates
4. **Conversation**: Chat conversations
5. **Suggestion**: AI-generated suggestions

### Model Relationships

- User has many Resumes
- Resume belongs to a Template
- Resume has many Suggestions
- User has many Conversations

## Services Architecture

### AI Service

Handles integration with external AI APIs (Gemini):

```python
from resume_generator.services.ai_service import AIService

ai_service = AIService()
suggestions = ai_service.analyze_content(resume_content)
```

### Chat Service

Manages chatbot conversations:

```python
from resume_generator.services.chat_service import ChatService

chat_service = ChatService()
response = chat_service.process_message(conversation_id, user_message)
```

### Export Service

Handles PDF and Word document generation:

```python
from resume_generator.services.export_service import ExportService

export_service = ExportService()
pdf_content = export_service.generate_pdf(resume)
```

### Template Service

Manages resume templates:

```python
from resume_generator.services.template_service import TemplateService

template_service = TemplateService()
rendered_resume = template_service.apply_template(resume, template_id)
```

## API Development

### Adding New Endpoints

1. Define the URL pattern in `urls.py`
2. Create a view function or class-based view in `views.py`
3. Add tests in the appropriate test directory
4. Update API documentation

### Response Format

All API responses should follow a consistent format:

```python
# Success response
return JsonResponse({
    "success": True,
    "data": result
})

# Error response
return JsonResponse({
    "success": False,
    "error": {
        "code": "ERROR_CODE",
        "message": "Human-readable error message"
    }
}, status=400)
```

## Frontend Development

### JavaScript Modules

The frontend is organized into modules:

- `static/js/main.js`: Main application logic
- `static/js/chat.js`: Chat interface functionality
- `static/js/templates.js`: Template selection and preview
- `static/js/export.js`: Export functionality
- `static/js/suggestions.js`: AI suggestion management

### CSS Organization

- `static/css/main.css`: Main styles
- `static/css/chat.css`: Chat-specific styles
- Component-based styling with SCSS partials

## Contributing

### Workflow

1. Fork the repository
2. Create a feature branch: `git checkout -b feature/new-feature`
3. Make your changes
4. Add tests for new functionality
5. Ensure all tests pass
6. Submit a pull request

### Pull Request Guidelines

- Include a clear description of changes
- Reference any related issues
- Include screenshots for UI changes
- Ensure all tests pass
- Update documentation as needed

### Code Review Process

1. All pull requests require review
2. Maintain code coverage above 90%
3. Ensure code passes all linting checks
4. Verify performance requirements are met

## Deployment

### Environment Variables

Required environment variables:

```
DEBUG=False
SECRET_KEY=your-secret-key
DATABASE_URL=your-database-url
GEMINI_API_KEY=your-gemini-api-key
ALLOWED_HOSTS=your-allowed-hosts
```

### Production Settings

- Use PostgreSQL in production
- Configure Redis for caching
- Set up proper logging
- Enable HTTPS
- Configure static file serving

### Docker Deployment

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

## Performance Considerations

- Database queries should be optimized
- Use select_related and prefetch_related appropriately
- Implement caching for frequently accessed data
- Optimize static file serving
- Monitor API response times

## Security Best Practices

- Validate all user input
- Use Django's built-in CSRF protection
- Implement proper authentication and authorization
- Keep dependencies updated
- Use environment variables for sensitive data
- Implement rate limiting for API endpoints

## Troubleshooting

### Common Issues

1. **Database Migration Errors**
   - Delete migration files and recreate
   - Check for model dependencies

2. **Static Files Not Loading**
   - Run `collectstatic` command
   - Check STATIC_URL and STATIC_ROOT settings

3. **API Not Responding**
   - Check URL patterns
   - Verify request/response format

### Debugging Tips

- Use Django Debug Toolbar in development
- Add logging to track issues
- Use Django shell for testing models
- Check browser console for frontend issues

## Resources

- [Django Documentation](https://docs.djangoproject.com/)
- [Django REST Framework](https://www.django-rest-framework.org/)
- [JavaScript MDN](https://developer.mozilla.org/en-US/docs/Web/JavaScript)
- [Bootstrap Documentation](https://getbootstrap.com/docs/)