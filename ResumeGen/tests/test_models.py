"""
Tests for resume_generator models."""
from django.test import TestCase
from django.contrib.auth import get_user_model
from django.utils import timezone
from datetime import timedelta
from resume_generator.models import User, Resume, Template, Conversation, Suggestion, Export

User = get_user_model()


class UserModelTest(TestCase):
    """Test cases for the User model."""
    
    def setUp(self):
        """Set up test data."""
        self.user_data = {
            'username': 'testuser',
            'email': 'test@example.com',
            'password': 'testpass123',
            'first_name': 'Test',
            'last_name': 'User'
        }
    
    def test_create_user(self):
        """Test creating a user."""
        user = User.objects.create_user(**self.user_data)
        self.assertEqual(user.username, self.user_data['username'])
        self.assertEqual(user.email, self.user_data['email'])
        self.assertEqual(user.first_name, self.user_data['first_name'])
        self.assertEqual(user.last_name, self.user_data['last_name'])
    
    def test_user_str_representation(self):
        """Test user string representation."""
        user = User.objects.create_user(**self.user_data)
        self.assertEqual(str(user), self.user_data['username'])


class TemplateModelTest(TestCase):
    """Test cases for the Template model."""
    
    def setUp(self):
        """Set up test data."""
        self.template_data = {
            'name': 'Test Template',
            'description': 'A test template',
            'css_styles': 'body { font-family: Arial; }',
            'html_structure': '<html><body>{{ content }}</body></html>',
            'is_active': True,
            'is_premium': False
        }
    
    def test_create_template(self):
        """Test creating a template."""
        template = Template.objects.create(**self.template_data)
        self.assertEqual(template.name, self.template_data['name'])
        self.assertEqual(template.description, self.template_data['description'])
        self.assertEqual(template.is_active, self.template_data['is_active'])
        self.assertEqual(template.is_premium, self.template_data['is_premium'])
    
    def test_template_str_representation(self):
        """Test template string representation."""
        template = Template.objects.create(**self.template_data)
        self.assertEqual(str(template), self.template_data['name'])


class ResumeModelTest(TestCase):
    """Test cases for the Resume model."""
    
    def setUp(self):
        """Set up test data."""
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123'
        )
        self.template = Template.objects.create(
            name='Test Template',
            css_styles='body { font-family: Arial; }',
            html_structure='<html><body>{{ content }}</body></html>'
        )
        self.resume_data = {
            'user': self.user,
            'template': self.template,
            'title': 'Test Resume',
            'summary': 'A test resume',
            'personal_info': {'name': 'Test User', 'email': 'test@example.com'},
            'experience': [
                {
                    'company': 'Test Company',
                    'position': 'Test Position',
                    'duration': '2020-2023',
                    'description': 'Test description'
                }
            ],
            'education': [
                {
                    'institution': 'Test University',
                    'degree': 'Test Degree',
                    'duration': '2016-2020'
                }
            ],
            'skills': ['Python', 'Django', 'JavaScript'],
            'projects': [
                {
                    'name': 'Test Project',
                    'description': 'Test project description'
                }
            ]
        }
    
    def test_create_resume(self):
        """Test creating a resume."""
        resume = Resume.objects.create(**self.resume_data)
        self.assertEqual(resume.title, self.resume_data['title'])
        self.assertEqual(resume.user, self.resume_data['user'])
        self.assertEqual(resume.template, self.resume_data['template'])
    
    def test_resume_str_representation(self):
        """Test resume string representation."""
        resume = Resume.objects.create(**self.resume_data)
        expected = f"{self.resume_data['title']} - {self.user.username}"
        self.assertEqual(str(resume), expected)


class ConversationModelTest(TestCase):
    """Test cases for the Conversation model."""
    
    def setUp(self):
        """Set up test data."""
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123'
        )
        self.template = Template.objects.create(
            name='Test Template',
            css_styles='body { font-family: Arial; }',
            html_structure='<html><body>{{ content }}</body></html>'
        )
        self.resume = Resume.objects.create(
            user=self.user,
            template=self.template,
            title='Test Resume'
        )
        self.conversation_data = {
            'user': self.user,
            'resume': self.resume,
            'messages': [
                {
                    'id': 'msg_1',
                    'type': 'bot',
                    'content': 'Welcome! Let\'s start with your name.',
                    'timestamp': timezone.now().isoformat()
                }
            ],
            'context': {'step': 'welcome'},
            'current_step': 'welcome',
            'is_completed': False
        }
    
    def test_create_conversation(self):
        """Test creating a conversation."""
        conversation = Conversation.objects.create(**self.conversation_data)
        self.assertEqual(conversation.user, self.conversation_data['user'])
        self.assertEqual(conversation.resume, self.conversation_data['resume'])
        self.assertEqual(conversation.current_step, self.conversation_data['current_step'])
        self.assertEqual(conversation.is_completed, self.conversation_data['is_completed'])
    
    def test_conversation_str_representation(self):
        """Test conversation string representation."""
        conversation = Conversation.objects.create(**self.conversation_data)
        expected = f"Conversation for {self.resume.title}"
        self.assertEqual(str(conversation), expected)


class SuggestionModelTest(TestCase):
    """Test cases for the Suggestion model."""
    
    def setUp(self):
        """Set up test data."""
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123'
        )
        self.template = Template.objects.create(
            name='Test Template',
            css_styles='body { font-family: Arial; }',
            html_structure='<html><body>{{ content }}</body></html>'
        )
        self.resume = Resume.objects.create(
            user=self.user,
            template=self.template,
            title='Test Resume'
        )
        self.suggestion_data = {
            'resume': self.resume,
            'section': 'summary',
            'original_text': 'Experienced software developer',
            'suggested_text': 'Results-driven software developer with 5+ years of experience',
            'explanation': 'Added quantifiable experience and stronger action verb',
            'confidence_score': 0.85,
            'suggestion_type': 'quantification'
        }
    
    def test_create_suggestion(self):
        """Test creating a suggestion."""
        suggestion = Suggestion.objects.create(**self.suggestion_data)
        self.assertEqual(suggestion.resume, self.suggestion_data['resume'])
        self.assertEqual(suggestion.section, self.suggestion_data['section'])
        self.assertEqual(suggestion.original_text, self.suggestion_data['original_text'])
        self.assertEqual(suggestion.suggested_text, self.suggestion_data['suggested_text'])
        self.assertEqual(suggestion.confidence_score, self.suggestion_data['confidence_score'])
        self.assertEqual(suggestion.suggestion_type, self.suggestion_data['suggestion_type'])
        self.assertFalse(suggestion.is_applied)
    
    def test_suggestion_str_representation(self):
        """Test suggestion string representation."""
        suggestion = Suggestion.objects.create(**self.suggestion_data)
        expected = f"Suggestion for {self.resume.title} - {self.suggestion_data['section']}"
        self.assertEqual(str(suggestion), expected)


class ExportModelTest(TestCase):
    """Test cases for the Export model."""
    
    def setUp(self):
        """Set up test data."""
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123'
        )
        self.template = Template.objects.create(
            name='Test Template',
            css_styles='body { font-family: Arial; }',
            html_structure='<html><body>{{ content }}</body></html>'
        )
        self.resume = Resume.objects.create(
            user=self.user,
            template=self.template,
            title='Test Resume'
        )
        self.export_data = {
            'resume': self.resume,
            'user': self.user,
            'format': 'pdf',
            'file_path': 'exports/test_resume.pdf',
            'file_size': 12345,
            'expires_at': timezone.now() + timedelta(hours=24)
        }
    
    def test_create_export(self):
        """Test creating an export."""
        export = Export.objects.create(**self.export_data)
        self.assertEqual(export.resume, self.export_data['resume'])
        self.assertEqual(export.user, self.export_data['user'])
        self.assertEqual(export.format, self.export_data['format'])
        self.assertEqual(export.file_path, self.export_data['file_path'])
        self.assertEqual(export.file_size, self.export_data['file_size'])
    
    def test_export_str_representation(self):
        """Test export string representation."""
        export = Export.objects.create(**self.export_data)
        expected = f"PDF export for {self.resume.title}"
        self.assertEqual(str(export), expected)
    
    def test_export_is_expired(self):
        """Test export expiration check."""
        export = Export.objects.create(**self.export_data)
        # Should not be expired initially
        self.assertFalse(export.is_expired)
        
        # Test with expired export
        expired_export_data = self.export_data.copy()
        expired_export_data['expires_at'] = timezone.now() - timedelta(hours=1)
        expired_export = Export.objects.create(**expired_export_data)
        self.assertTrue(expired_export.is_expired)