# Quick Start Guide

This guide will help you get the AI-Powered Resume Generator running in just a few minutes.

## Prerequisites

- Python 3.8 or higher
- pip (Python package manager)
- Git

## 1. Clone the Repository

```bash
git clone https://github.com/your-username/resume-generator.git
cd resume-generator
```

## 2. Set Up Virtual Environment

```bash
# Create virtual environment
python -m venv venv

# Activate virtual environment
# On Windows:
venv\Scripts\activate
# On macOS/Linux:
source venv/bin/activate
```

## 3. Install Dependencies

```bash
pip install -r requirements.txt
```

## 4. Configure Environment Variables

```bash
cp .env.example .env
```

Edit the `.env` file with your configuration:

```
DEBUG=True
SECRET_KEY=your-secret-key-here
DATABASE_URL=sqlite:///db.sqlite3
GEMINI_API_KEY=your-gemini-api-key
```

## 5. Set Up the Database

```bash
python manage.py makemigrations
python manage.py migrate
python manage.py loaddata resume_generator/fixtures/default_templates.json
```

## 6. Create a Superuser

```bash
python manage.py createsuperuser
```

## 7. Run the Development Server

```bash
python manage.py runserver
```

## 8. Access the Application

Open your browser and navigate to http://127.0.0.1:8000/

## What's Next?

- Create an account and log in
- Try the AI-powered chatbot to create your first resume
- Explore different templates
- Export your resume in PDF or Word format

## Need Help?

- Check the [User Guide](docs/user-guide.md) for detailed instructions
- See the [Troubleshooting Guide](docs/troubleshooting.md) for common issues
- Visit our [Documentation](docs/) for more information