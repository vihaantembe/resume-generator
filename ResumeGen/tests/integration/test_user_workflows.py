"""
Integration tests for critical user workflows.
These tests verify that end-to-end user journeys work correctly.
"""

from django.test import TestCase, Client
from django.urls import reverse
from django.contrib.auth.models import User
from django.core.files.uploadedfile import SimpleUploadedFile
from unittest.mock import patch, MagicMock
import json
import io
from resume_generator.models import Resume, Template, Conversation, Suggestion


class UserWorkflowTestCase(TestCase):
    """Test case for user workflows."""
    
    def setUp(self):
        """Set up test data."""
        self.client = Client()
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123'
        )
        self.template = Template.objects.create(
            name='Professional',
            description='A professional resume template',
            file_path='templates/professional.html'
        )
    
    def test_complete_resume_creation_workflow(self):
        """Test the complete workflow of creating a resume."""
        # 1. User logs in
        login_response = self.client.post(reverse('login'), {
            'username': 'testuser',
            'password': 'testpass123'
        })
        self.assertEqual(login_response.status_code, 302)  # Redirect after login
        
        # 2. User navigates to resume creation page
        create_response = self.client.get(reverse('resume_create'))
        self.assertEqual(create_response.status_code, 200)
        
        # 3. User fills out the resume form
        form_data = {
            'title': 'Software Engineer Resume',
            'content': 'Experienced software engineer with 5 years of experience.',
            'template': self.template.id
        }
        submit_response = self.client.post(reverse('resume_create'), form_data)
        self.assertEqual(submit_response.status_code, 302)  # Redirect after creation
        
        # 4. Verify resume was created
        resume = Resume.objects.get(title='Software Engineer Resume')
        self.assertEqual(resume.user, self.user)
        self.assertEqual(resume.template, self.template)
        
        # 5. User views the resume list
        list_response = self.client.get(reverse('resume_list'))
        self.assertEqual(list_response.status_code, 200)
        self.assertContains(list_response, 'Software Engineer Resume')
        
        # 6. User previews the resume
        preview_response = self.client.get(reverse('resume_preview', args=[resume.id]))
        self.assertEqual(preview_response.status_code, 200)
        self.assertContains(preview_response, 'Experienced software engineer')
    
    def test_complete_chatbot_workflow(self):
        """Test the complete workflow of using the AI chatbot."""
        # 1. User logs in
        self.client.post(reverse('login'), {
            'username': 'testuser',
            'password': 'testpass123'
        })
        
        # 2. User starts a chat conversation
        with patch('resume_generator.services.chat_service.ChatService.start_conversation') as mock_start:
            mock_start.return_value = 'conv_12345'
            
            start_response = self.client.post(reverse('chat_start'), {
                'resume_id': ''
            })
            self.assertEqual(start_response.status_code, 200)
            
            # Verify conversation was started
            mock_start.assert_called_once()
        
        # 3. User sends messages to the chatbot
        with patch('resume_generator.services.chat_service.ChatService.process_message') as mock_process:
            mock_process.return_value = "What is your email address?"
            
            message_response = self.client.post(reverse('chat_message'), {
                'conversation_id': 'conv_12345',
                'message': 'John Doe'
            })
            self.assertEqual(message_response.status_code, 200)
            
            # Verify message was processed
            mock_process.assert_called_once_with('conv_12345', 'John Doe')
        
        # 4. User gets conversation history
        with patch('resume_generator.services.chat_service.ChatService.get_conversation_history') as mock_history:
            mock_history.return_value = [
                {'sender': 'user', 'message': 'John Doe', 'timestamp': '2023-01-01T12:00:00Z'},
                {'sender': 'bot', 'message': 'What is your email address?', 'timestamp': '2023-01-01T12:00:30Z'}
            ]
            
            history_response = self.client.get(reverse('chat_history', args=['conv_12345']))
            self.assertEqual(history_response.status_code, 200)
            
            # Verify history was retrieved
            mock_history.assert_called_once_with('conv_12345')
    
    def test_complete_ai_suggestion_workflow(self):
        """Test the complete workflow of using AI suggestions."""
        # 1. User logs in and creates a resume
        self.client.post(reverse('login'), {
            'username': 'testuser',
            'password': 'testpass123'
        })
        
        resume = Resume.objects.create(
            user=self.user,
            title='Test Resume',
            content='I am a software engineer.',
            template=self.template
        )
        
        # 2. User requests AI suggestions
        with patch('resume_generator.services.ai_service.AIService.analyze_content') as mock_analyze:
            mock_analyze.return_value = [
                {
                    'type': 'improvement',
                    'original': 'I am a software engineer.',
                    'suggested': 'Experienced software engineer with expertise in full-stack development.',
                    'confidence': 0.85,
                    'reason': 'More specific and impactful language'
                }
            ]
            
            suggestion_response = self.client.post(reverse('ai_suggestions'), {
                'resume_id': resume.id,
                'section': 'summary',
                'content': 'I am a software engineer.'
            })
            self.assertEqual(suggestion_response.status_code, 200)
            
            # Verify suggestions were generated
            mock_analyze.assert_called_once_with('I am a software engineer.')
        
        # 3. User applies a suggestion
        with patch('resume_generator.services.ai_service.AIService.apply_suggestion') as mock_apply:
            mock_apply.return_value = 'Experienced software engineer with expertise in full-stack development.'
            
            apply_response = self.client.post(reverse('apply_suggestion'), {
                'suggestion_id': 'sug_123',
                'resume_id': resume.id
            })
            self.assertEqual(apply_response.status_code, 200)
            
            # Verify suggestion was applied
            mock_apply.assert_called_once_with('sug_123')
    
    def test_complete_template_selection_workflow(self):
        """Test the complete workflow of selecting and applying templates."""
        # 1. User logs in and creates a resume
        self.client.post(reverse('login'), {
            'username': 'testuser',
            'password': 'testpass123'
        })
        
        resume = Resume.objects.create(
            user=self.user,
            title='Test Resume',
            content='Test content',
            template=self.template
        )
        
        # 2. User browses available templates
        template_response = self.client.get(reverse('template_list'))
        self.assertEqual(template_response.status_code, 200)
        self.assertContains(template_response, 'Professional')
        
        # 3. User previews a template
        with patch('resume_generator.services.template_service.TemplateService.preview_template') as mock_preview:
            mock_preview.return_value = '<html><body>Preview content</body></html>'
            
            preview_response = self.client.get(reverse('template_preview', args=[self.template.id]))
            self.assertEqual(preview_response.status_code, 200)
            
            # Verify preview was generated
            mock_preview.assert_called_once_with(self.template.id)
        
        # 4. User applies a new template
        new_template = Template.objects.create(
            name='Modern',
            description='A modern resume template',
            file_path='templates/modern.html'
        )
        
        apply_response = self.client.post(reverse('apply_template', args=[resume.id]), {
            'template_id': new_template.id
        })
        self.assertEqual(apply_response.status_code, 302)  # Redirect after applying
        
        # Verify template was applied
        updated_resume = Resume.objects.get(id=resume.id)
        self.assertEqual(updated_resume.template, new_template)
    
    def test_complete_export_workflow(self):
        """Test the complete workflow of exporting a resume."""
        # 1. User logs in and creates a resume
        self.client.post(reverse('login'), {
            'username': 'testuser',
            'password': 'testpass123'
        })
        
        resume = Resume.objects.create(
            user=self.user,
            title='Test Resume',
            content='Test content',
            template=self.template
        )
        
        # 2. User exports to PDF
        with patch('resume_generator.services.export_service.ExportService.generate_pdf') as mock_pdf:
            mock_pdf.return_value = b'%PDF-1.4 mock pdf content'
            
            pdf_response = self.client.post(reverse('export_resume', args=[resume.id]), {
                'format': 'pdf'
            })
            self.assertEqual(pdf_response.status_code, 200)
            self.assertEqual(pdf_response['Content-Type'], 'application/pdf')
            
            # Verify PDF was generated
            mock_pdf.assert_called_once_with(resume)
        
        # 3. User exports to Word
        with patch('resume_generator.services.export_service.ExportService.generate_word') as mock_word:
            mock_word.return_value = b'mock docx content'
            
            word_response = self.client.post(reverse('export_resume', args=[resume.id]), {
                'format': 'docx'
            })
            self.assertEqual(word_response.status_code, 200)
            self.assertEqual(word_response['Content-Type'], 'application/vnd.openxmlformats-officedocument.wordprocessingml.document')
            
            # Verify Word document was generated
            mock_word.assert_called_once_with(resume)
    
    def test_complete_user_registration_workflow(self):
        """Test the complete workflow of user registration."""
        # 1. User visits registration page
        register_response = self.client.get(reverse('register'))
        self.assertEqual(register_response.status_code, 200)
        
        # 2. User fills out registration form
        form_data = {
            'username': 'newuser',
            'email': 'newuser@example.com',
            'password1': 'newpass123',
            'password2': 'newpass123'
        }
        submit_response = self.client.post(reverse('register'), form_data)
        self.assertEqual(submit_response.status_code, 302)  # Redirect after registration
        
        # 3. Verify user was created
        new_user = User.objects.get(username='newuser')
        self.assertEqual(new_user.email, 'newuser@example.com')
        
        # 4. User can log in with new credentials
        login_response = self.client.post(reverse('login'), {
            'username': 'newuser',
            'password': 'newpass123'
        })
        self.assertEqual(login_response.status_code, 302)  # Redirect after login
        
        # 5. User can access protected pages
        dashboard_response = self.client.get(reverse('resume_list'))
        self.assertEqual(dashboard_response.status_code, 200)
    
    def test_complete_resume_editing_workflow(self):
        """Test the complete workflow of editing a resume."""
        # 1. User logs in and creates a resume
        self.client.post(reverse('login'), {
            'username': 'testuser',
            'password': 'testpass123'
        })
        
        resume = Resume.objects.create(
            user=self.user,
            title='Original Resume',
            content='Original content',
            template=self.template
        )
        
        # 2. User edits the resume
        edit_response = self.client.get(reverse('resume_edit', args=[resume.id]))
        self.assertEqual(edit_response.status_code, 200)
        
        # 3. User submits edited content
        form_data = {
            'title': 'Updated Resume',
            'content': 'Updated content with more details',
            'template': self.template.id
        }
        submit_response = self.client.post(reverse('resume_edit', args=[resume.id]), form_data)
        self.assertEqual(submit_response.status_code, 302)  # Redirect after update
        
        # 4. Verify resume was updated
        updated_resume = Resume.objects.get(id=resume.id)
        self.assertEqual(updated_resume.title, 'Updated Resume')
        self.assertEqual(updated_resume.content, 'Updated content with more details')
    
    def test_complete_resume_deletion_workflow(self):
        """Test the complete workflow of deleting a resume."""
        # 1. User logs in and creates a resume
        self.client.post(reverse('login'), {
            'username': 'testuser',
            'password': 'testpass123'
        })
        
        resume = Resume.objects.create(
            user=self.user,
            title='Resume to Delete',
            content='Content to delete',
            template=self.template
        )
        
        # 2. User views the resume list
        list_response = self.client.get(reverse('resume_list'))
        self.assertEqual(list_response.status_code, 200)
        self.assertContains(list_response, 'Resume to Delete')
        
        # 3. User deletes the resume
        delete_response = self.client.post(reverse('resume_delete', args=[resume.id]))
        self.assertEqual(delete_response.status_code, 302)  # Redirect after deletion
        
        # 4. Verify resume was deleted
        with self.assertRaises(Resume.DoesNotExist):
            Resume.objects.get(id=resume.id)
        
        # 5. Verify resume is no longer in the list
        updated_list_response = self.client.get(reverse('resume_list'))
        self.assertEqual(updated_list_response.status_code, 200)
        self.assertNotContains(updated_list_response, 'Resume to Delete')
    
    def test_complete_api_workflow(self):
        """Test the complete workflow using API endpoints."""
        # 1. User logs in
        login_response = self.client.post('/api/v1/auth/login/', {
            'username': 'testuser',
            'password': 'testpass123'
        }, content_type='application/json')
        self.assertEqual(login_response.status_code, 200)
        
        # 2. User creates a resume via API
        create_response = self.client.post('/api/v1/resumes/', {
            'title': 'API Resume',
            'content': 'Created via API',
            'template_id': self.template.id
        }, content_type='application/json')
        self.assertEqual(create_response.status_code, 201)  # Created
        
        # 3. User gets resume list via API
        list_response = self.client.get('/api/v1/resumes/')
        self.assertEqual(list_response.status_code, 200)
        data = json.loads(list_response.content)
        self.assertEqual(len(data['results']), 1)
        self.assertEqual(data['results'][0]['title'], 'API Resume')
        
        # 4. User gets templates via API
        template_response = self.client.get('/api/v1/templates/')
        self.assertEqual(template_response.status_code, 200)
        template_data = json.loads(template_response.content)
        self.assertGreater(len(template_data['results']), 0)