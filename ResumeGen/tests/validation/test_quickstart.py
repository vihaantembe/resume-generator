"""
Validation tests for QUICKSTART.md instructions.
These tests verify that the quickstart instructions work correctly.
"""

import os
import subprocess
import unittest
from django.test import TestCase
from django.core.management import execute_from_command_line
from django.contrib.auth.models import User
from resume_generator.models import Template, Resume


class QuickStartValidationTestCase(TestCase):
    """Test case to validate QUICKSTART.md instructions."""
    
    def test_requirements_file_exists(self):
        """Test that requirements.txt exists and is readable."""
        self.assertTrue(os.path.exists('requirements.txt'))
        
        with open('requirements.txt', 'r') as f:
            requirements = f.read()
            self.assertIn('django', requirements)
    
    def test_env_example_exists(self):
        """Test that .env.example exists and contains required variables."""
        self.assertTrue(os.path.exists('.env.example'))
        
        with open('.env.example', 'r') as f:
            env_example = f.read()
            self.assertIn('SECRET_KEY', env_example)
            self.assertIn('DATABASE_URL', env_example)
            self.assertIn('GEMINI_API_KEY', env_example)
    
    def test_database_migrations(self):
        """Test that database migrations run successfully."""
        try:
            execute_from_command_line(['manage.py', 'makemigrations'])
            execute_from_command_line(['manage.py', 'migrate'])
            self.assertTrue(True)  # If we get here, migrations succeeded
        except Exception as e:
            self.fail(f"Database migrations failed: {e}")
    
    def test_default_templates_fixture(self):
        """Test that default templates can be loaded."""
        try:
            execute_from_command_line([
                'manage.py', 
                'loaddata', 
                'resume_generator/fixtures/default_templates.json'
            ])
            self.assertTrue(True)  # If we get here, fixture loading succeeded
        except Exception as e:
            self.fail(f"Fixture loading failed: {e}")
    
    def test_templates_loaded(self):
        """Test that templates are loaded after fixture loading."""
        # First load the fixture
        try:
            execute_from_command_line([
                'manage.py', 
                'loaddata', 
                'resume_generator/fixtures/default_templates.json'
            ])
        except:
            pass  # May already be loaded
        
        # Check if templates exist
        templates = Template.objects.all()
        self.assertGreater(templates.count(), 0, "No templates found after loading fixture")
    
    def test_superuser_creation(self):
        """Test that superuser can be created."""
        # Create a superuser
        User.objects.create_superuser(
            username='admin',
            email='admin@example.com',
            password='admin123'
        )
        
        # Verify superuser exists
        admin_user = User.objects.get(username='admin')
        self.assertTrue(admin_user.is_superuser)
        self.assertTrue(admin_user.is_staff)
    
    def test_server_startup(self):
        """Test that the server can start without errors."""
        # This test checks if the server configuration is valid
        # We can't actually start the server in a test, but we can check the configuration
        try:
            from django.core.management import call_command
            call_command('check')
            self.assertTrue(True)  # If we get here, configuration is valid
        except Exception as e:
            self.fail(f"Server configuration check failed: {e}")
    
    def test_homepage_accessible(self):
        """Test that the homepage is accessible."""
        response = self.client.get('/')
        self.assertEqual(response.status_code, 200)
    
    def test_registration_page_accessible(self):
        """Test that the registration page is accessible."""
        response = self.client.get('/register/')
        self.assertEqual(response.status_code, 200)
    
    def test_login_page_accessible(self):
        """Test that the login page is accessible."""
        response = self.client.get('/login/')
        self.assertEqual(response.status_code, 200)
    
    def test_user_registration(self):
        """Test that a new user can register."""
        response = self.client.post('/register/', {
            'username': 'testuser',
            'email': 'test@example.com',
            'password1': 'testpass123',
            'password2': 'testpass123'
        })
        
        # Check if user was created
        self.assertTrue(User.objects.filter(username='testuser').exists())
    
    def test_user_login(self):
        """Test that a user can log in."""
        # Create a user
        user = User.objects.create_user(
            username='testuser',
            password='testpass123'
        )
        
        # Log in
        response = self.client.post('/login/', {
            'username': 'testuser',
            'password': 'testpass123'
        })
        
        # Check if login was successful
        self.assertEqual(response.status_code, 302)  # Redirect after successful login
    
    def test_resume_creation(self):
        """Test that a resume can be created."""
        # Create and log in a user
        user = User.objects.create_user(
            username='testuser',
            password='testpass123'
        )
        self.client.login(username='testuser', password='testpass123')
        
        # Get a template
        template = Template.objects.first()
        self.assertIsNotNone(template, "No templates found. Load fixtures first.")
        
        # Create a resume
        response = self.client.post('/resume/create/', {
            'title': 'Test Resume',
            'content': 'Test content',
            'template': template.id
        })
        
        # Check if resume was created
        self.assertTrue(Resume.objects.filter(title='Test Resume').exists())
    
    def test_template_list_accessible(self):
        """Test that the template list is accessible."""
        # Create and log in a user
        user = User.objects.create_user(
            username='testuser',
            password='testpass123'
        )
        self.client.login(username='testuser', password='testpass123')
        
        # Access template list
        response = self.client.get('/templates/')
        self.assertEqual(response.status_code, 200)
    
    def test_chat_interface_accessible(self):
        """Test that the chat interface is accessible."""
        # Create and log in a user
        user = User.objects.create_user(
            username='testuser',
            password='testpass123'
        )
        self.client.login(username='testuser', password='testpass123')
        
        # Access chat interface
        response = self.client.get('/chat/')
        self.assertEqual(response.status_code, 200)
    
    def test_static_files_served(self):
        """Test that static files are served correctly."""
        # Test CSS file
        response = self.client.get('/static/css/main.css')
        self.assertEqual(response.status_code, 200)
        
        # Test JavaScript file
        response = self.client.get('/static/js/main.js')
        self.assertEqual(response.status_code, 200)
    
    def test_admin_interface_accessible(self):
        """Test that the admin interface is accessible."""
        # Create a superuser
        admin_user = User.objects.create_superuser(
            username='admin',
            email='admin@example.com',
            password='admin123'
        )
        
        # Log in as admin
        self.client.login(username='admin', password='admin123')
        
        # Access admin interface
        response = self.client.get('/admin/')
        self.assertEqual(response.status_code, 200)
    
    def test_quickstart_steps_order(self):
        """Test that quickstart steps are in the correct order."""
        with open('QUICKSTART.md', 'r') as f:
            quickstart_content = f.read()
        
        # Check that steps are in the correct order
        steps = [
            "Clone the Repository",
            "Set Up Virtual Environment",
            "Install Dependencies",
            "Configure Environment Variables",
            "Set Up the Database",
            "Create a Superuser",
            "Run the Development Server",
            "Access the Application"
        ]
        
        # Verify each step appears after the previous one
        for i in range(len(steps) - 1):
            current_step_pos = quickstart_content.find(steps[i])
            next_step_pos = quickstart_content.find(steps[i + 1])
            self.assertLess(current_step_pos, next_step_pos, 
                          f"Step '{steps[i]}' should come before '{steps[i + 1]}'")
    
    def test_quickstart_commands_valid(self):
        """Test that commands in quickstart are valid."""
        with open('QUICKSTART.md', 'r') as f:
            quickstart_content = f.read()
        
        # Check for common command patterns
        commands = [
            "git clone",
            "python -m venv",
            "pip install",
            "python manage.py makemigrations",
            "python manage.py migrate",
            "python manage.py loaddata",
            "python manage.py createsuperuser",
            "python manage.py runserver"
        ]
        
        for command in commands:
            self.assertIn(command, quickstart_content, 
                         f"Command '{command}' should be in QUICKSTART.md")


if __name__ == '__main__':
    unittest.main()