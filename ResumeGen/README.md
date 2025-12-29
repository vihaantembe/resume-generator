# AI-Powered Resume Generator

An intelligent resume building platform that uses AI to help users create professional resumes through an interactive chat interface.

## Features

- **AI-Powered Chat**: Interactive chatbot that guides users through creating a professional resume
- **Smart Suggestions**: AI-powered recommendations to improve resume content and impact
- **Professional Templates**: Multiple professionally designed templates for different industries
- **Export Options**: Download resumes in PDF and Word formats
- **Real-time Preview**: See how your resume looks as you build it
- **Progress Tracking**: Visual indicators of completion progress

## Technology Stack

- **Backend**: Django 4.x with Python 3.11
- **Frontend**: Vanilla HTML5, CSS3, and JavaScript ES6
- **Database**: SQLite with Django ORM
- **AI Integration**: Google's Gemini API for intelligent suggestions
- **Export**: ReportLab for PDF, python-docx for Word

## Installation

1. Clone the repository:
   ```bash
   git clone https://github.com/yourusername/resume-generator.git
   cd resume-generator
   ```

2. Create a virtual environment:
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

4. Set up environment variables:
   ```bash
   cp .env.example .env
   # Edit .env with your configuration
   ```

5. Run migrations:
   ```bash
   python manage.py migrate
   ```

6. Create a superuser:
   ```bash
   python manage.py createsuperuser
   ```

7. Start the development server:
   ```bash
   python manage.py runserver
   ```

## Usage

1. Open your browser and navigate to `http://localhost:8000`
2. Sign up for a new account or log in
3. Click "Create Resume" to start the chat-based resume builder
4. Follow the AI chatbot's questions to build your resume
5. Review suggestions and apply improvements
6. Choose a template and export your resume

## API Endpoints

### Chat
- `POST /api/chat/start/` - Start a new conversation
- `POST /api/chat/message/` - Send a message and get AI response
- `GET /api/chat/history/{conversation_id}/` - Get conversation history

### Resume
- `POST /api/resume/` - Create a new resume
- `GET /api/resume/{id}/` - Get resume details
- `PUT /api/resume/{id}/` - Update resume content

### Templates
- `GET /api/templates/` - List available templates
- `POST /api/resume/{id}/apply-template/` - Apply template to resume

### Suggestions
- `POST /api/suggestions/generate/` - Generate AI suggestions
- `PUT /api/suggestions/{id}/apply/` - Apply a suggestion

### Export
- `POST /api/export/pdf/` - Generate PDF export
- `POST /api/export/word/` - Generate Word export

## Configuration

### Environment Variables

Create a `.env` file based on `.env.example`:

```env
# Django Settings
DEBUG=True
SECRET_KEY=your-secret-key-here
ALLOWED_HOSTS=localhost,127.0.0.1

# Google Gemini API
GEMINI_API_KEY=your-gemini-api-key-here
GEMINI_MODEL=gemini-pro

# Database
DB_NAME=resume_generator
DB_USER=postgres
DB_PASSWORD=password
DB_HOST=localhost
DB_PORT=5432

# Email Settings
EMAIL_HOST=smtp.gmail.com
EMAIL_PORT=587
EMAIL_HOST_USER=your-email@gmail.com
EMAIL_HOST_PASSWORD=your-email-password
EMAIL_USE_TLS=True
```

### Django Settings

Key settings in `resume_generator/settings.py`:

- `DEBUG`: Enable/disable debug mode
- `SECRET_KEY`: Django secret key
- `ALLOWED_HOSTS`: Allowed hosts for the application
- `DATABASES`: Database configuration
- `GEMINI_API_KEY`: API key for Google Gemini
- `STATIC_URL` and `STATIC_ROOT`: Static files configuration
- `MEDIA_URL` and `MEDIA_ROOT`: Media files configuration

## Development

### Running Tests

```bash
# Run all tests
python manage.py test

# Run with coverage
coverage run --source='.' manage.py test

# Run specific test module
python manage.py test resume_generator.tests.test_models
```

### Code Quality

```bash
# Format code
black .

# Check code style
flake8 .

# Sort imports
isort .

# Run all quality checks
black . && flake8 . && isort .
```

### Database Migrations

```bash
# Create new migrations
python manage.py makemigrations

# Apply migrations
python manage.py migrate
```

## Deployment

### Production Settings

1. Set `DEBUG=False` in production
2. Configure production database
3. Set up proper static files serving
4. Configure domain and SSL
5. Set up logging and monitoring

### Docker Deployment

```dockerfile
FROM python:3.11

WORKDIR /app

COPY requirements.txt .
RUN pip install -r requirements.txt

COPY . .

EXPOSE 8000

CMD ["python", "manage.py", "runserver", "0.0.0.0:8000"]
```

## Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Make your changes
4. Add tests for new functionality
5. Ensure all tests pass
6. Commit your changes (`git commit -am 'Add amazing feature'`)
7. Push to the branch (`git push origin feature/amazing-feature`)
8. Create a Pull Request

## License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## Support

For support and questions:
- Create an issue in the GitHub repository
- Check the documentation for common solutions

## Acknowledgments

- Google Gemini API for AI-powered suggestions
- Django framework for the web application
- ReportLab for PDF generation
- python-docx for Word document generation