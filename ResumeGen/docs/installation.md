# Installation Guide

This guide will help you install and set up the AI-Powered Resume Generator application on your local machine.

## Prerequisites

Before you begin, ensure you have the following installed:

- Python 3.8 or higher
- pip (Python package manager)
- virtualenv (recommended)
- Git

## Installation Steps

### 1. Clone the Repository

```bash
git clone https://github.com/your-username/resume-generator.git
cd resume-generator
```

### 2. Create a Virtual Environment

```bash
# Create a virtual environment
python -m venv venv

# Activate the virtual environment
# On Windows:
venv\Scripts\activate
# On macOS/Linux:
source venv/bin/activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Set Up Environment Variables

Create a `.env` file in the project root directory:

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

### 5. Set Up the Database

```bash
python manage.py makemigrations
python manage.py migrate
```

### 6. Create a Superuser

```bash
python manage.py createsuperuser
```

Follow the prompts to create an admin account.

### 7. Load Initial Data

```bash
python manage.py loaddata resume_generator/fixtures/default_templates.json
```

### 8. Run the Development Server

```bash
python manage.py runserver
```

The application will be available at http://127.0.0.1:8000/

## Verification

To verify the installation:

1. Open your browser and navigate to http://127.0.0.1:8000/
2. You should see the Resume Generator homepage
3. Try creating an account and logging in
4. Test the chatbot interface

## Troubleshooting

### Common Issues

1. **ModuleNotFoundError: No module named 'django'**
   - Make sure you activated your virtual environment
   - Run `pip install -r requirements.txt` again

2. **Database migration errors**
   - Delete the `db.sqlite3` file
   - Run `python manage.py makemigrations` and `python manage.py migrate` again

3. **Static files not loading**
   - Run `python manage.py collectstatic`
   - Ensure `DEBUG=True` in your `.env` file

For more troubleshooting tips, see the [Troubleshooting Guide](troubleshooting.md).