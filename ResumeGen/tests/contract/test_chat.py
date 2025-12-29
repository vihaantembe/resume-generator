"""
Contract tests for chat endpoints.
These tests verify that the API contracts are fulfilled correctly.
"""
import json
import pytest
from django.urls import reverse
from rest_framework.test import APITestCase
from rest_framework import status
from django.contrib.auth import get_user_model
from resume_generator.models import User, Resume, Conversation


class ChatContractTests(APITestCase):
    """Contract tests for chat endpoints."""
    
    def setUp(self):
        """Set up test data."""
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123'
        )
        
        # Create a default template
        from resume_generator.models import Template
        self.template = Template.objects.create(
            name="Default Template",
            description="A default template for testing",
            css_styles="body { font-family: Arial; }",
            html_structure="<html><body>{{ content }}</body></html>",
            is_active=True
        )
        
        # Create a resume
        self.resume = Resume.objects.create(
            user=self.user,
            template=self.template,
            title="Test Resume"
        )
        
        # Create a conversation
        self.conversation = Conversation.objects.create(
            user=self.user,
            resume=self.resume,
            current_step='welcome'
        )
    
    def test_chat_start_endpoint_exists(self):
        """Test that the chat start endpoint exists and is accessible."""
        url = reverse('resume_generator:api_chat_start')
        response = self.client.get(url)
        
        self.assertEqual(response.status_code, status.HTTP_405_METHOD_NOT_ALLOWED)
    
    def test_chat_start_contract(self):
        """Test the contract for starting a chat conversation."""
        url = reverse('resume_generator:api_chat_start')
        data = {
            'resume_title': 'Test Resume'
        }
        
        response = self.client.post(
            url,
            data=json.dumps(data),
            content_type='application/json',
            HTTP_AUTHORIZATION=f'Bearer {self.user.auth_token}'
        )
        
        # Verify response structure
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        response_data = response.json()
        
        # Check required fields
        self.assertIn('success', response_data)
        self.assertTrue(response_data['success'])
        
        # Check conversation data
        self.assertIn('conversation_id', response_data)
        self.assertIn('message', response_data)
        self.assertIn('current_step', response_data)
        
        # Verify message structure
        message = response_data['message']
        self.assertIn('id', message)
        self.assertIn('type', message)
        self.assertIn('content', message)
        self.assertIn('timestamp', message)
        self.assertEqual(message['type'], 'bot')
    
    def test_chat_start_creates_resume_and_conversation(self):
        """Test that starting a chat creates a new resume and conversation."""
        url = reverse('resume_generator:api_chat_start')
        data = {
            'resume_title': 'Another Test Resume'
        }
        
        initial_resume_count = Resume.objects.count()
        initial_conversation_count = Conversation.objects.count()
        
        response = self.client.post(
            url,
            data=json.dumps(data),
            content_type='application/json',
            HTTP_AUTHORIZATION=f'Bearer {self.user.auth_token}'
        )
        
        # Verify new objects were created
        self.assertEqual(Resume.objects.count(), initial_resume_count + 1)
        self.assertEqual(Conversation.objects.count(), initial_conversation_count + 1)
        
        # Verify the new resume is associated with the user
        new_resume = Resume.objects.latest('created_at')
        self.assertEqual(new_resume.user, self.user)
        self.assertEqual(new_resume.title, 'Another Test Resume')
    
    def test_chat_start_requires_authentication(self):
        """Test that the chat start endpoint requires authentication."""
        url = reverse('resume_generator:api_chat_start')
        data = {
            'resume_title': 'Test Resume'
        }
        
        # Test without authentication
        response = self.client.post(
            url,
            data=json.dumps(data),
            content_type='application/json'
        )
        
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)
    
    def test_chat_message_endpoint_exists(self):
        """Test that the chat message endpoint exists and is accessible."""
        url = reverse('resume_generator:api_chat_message')
        response = self.client.get(url)
        
        self.assertEqual(response.status_code, status.HTTP_405_METHOD_NOT_ALLOWED)
    
    def test_chat_message_contract(self):
        """Test the contract for sending a chat message."""
        url = reverse('resume_generator:api_chat_message')
        data = {
            'conversation_id': str(self.conversation.id),
            'message': 'My name is John Doe'
        }
        
        response = self.client.post(
            url,
            data=json.dumps(data),
            content_type='application/json',
            HTTP_AUTHORIZATION=f'Bearer {self.user.auth_token}'
        )
        
        # Verify response structure
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        response_data = response.json()
        
        # Check required fields
        self.assertIn('success', response_data)
        self.assertTrue(response_data['success'])
        
        # Check response data
        self.assertIn('message', response_data)
        self.assertIn('current_step', response_data)
        self.assertIn('resume_update', response_data)
        
        # Verify message structure
        message = response_data['message']
        self.assertIn('id', message)
        self.assertIn('type', message)
        self.assertIn('content', message)
        self.assertIn('timestamp', message)
        self.assertEqual(message['type'], 'bot')
    
    def test_chat_message_updates_conversation(self):
        """Test that sending a message updates the conversation."""
        url = reverse('resume_generator:api_chat_message')
        data = {
            'conversation_id': str(self.conversation.id),
            'message': 'My email is john@example.com'
        }
        
        initial_message_count = len(self.conversation.messages)
        
        response = self.client.post(
            url,
            data=json.dumps(data),
            content_type='application/json',
            HTTP_AUTHORIZATION=f'Bearer {self.user.auth_token}'
        )
        
        # Refresh conversation from database
        self.conversation.refresh_from_db()
        
        # Verify messages were added
        self.assertEqual(len(self.conversation.messages), initial_message_count + 2)  # User message + bot response
        
        # Verify current step was updated
        self.assertNotEqual(self.conversation.current_step, 'welcome')
    
    def test_chat_message_requires_authentication(self):
        """Test that the chat message endpoint requires authentication."""
        url = reverse('resume_generator:api_chat_message')
        data = {
            'conversation_id': str(self.conversation.id),
            'message': 'Test message'
        }
        
        # Test without authentication
        response = self.client.post(
            url,
            data=json.dumps(data),
            content_type='application/json'
        )
        
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)
    
    def test_chat_history_endpoint_exists(self):
        """Test that the chat history endpoint exists and is accessible."""
        url = reverse('resume_generator:api_chat_history', kwargs={'conversation_id': self.conversation.id})
        response = self.client.get(url)
        
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)
    
    def test_chat_history_contract(self):
        """Test the contract for retrieving chat history."""
        url = reverse('resume_generator:api_chat_history', kwargs={'conversation_id': self.conversation.id})
        
        response = self.client.get(
            url,
            HTTP_AUTHORIZATION=f'Bearer {self.user.auth_token}'
        )
        
        # Verify response structure
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        response_data = response.json()
        
        # Check required fields
        self.assertIn('success', response_data)
        self.assertTrue(response_data['success'])
        
        # Check conversation data
        self.assertIn('conversation', response_data)
        conversation_data = response_data['conversation']
        
        # Verify conversation structure
        self.assertIn('id', conversation_data)
        self.assertIn('messages', conversation_data)
        self.assertIn('current_step', conversation_data)
        self.assertIn('is_completed', conversation_data)
        
        # Verify messages are included
        self.assertIsInstance(conversation_data['messages'], list)
    
    def test_chat_history_returns_only_user_conversations(self):
        """Test that chat history endpoint only returns conversations for the authenticated user."""
        # Create another user and conversation
        other_user = User.objects.create_user(
            username='otheruser',
            email='other@example.com',
            password='testpass123'
        )
        
        other_conversation = Conversation.objects.create(
            user=other_user,
            resume=self.resume,
            current_step='welcome'
        )
        
        url = reverse('resume_generator:api_chat_history', kwargs={'conversation_id': other_conversation.id})
        
        response = self.client.get(
            url,
            HTTP_AUTHORIZATION=f'Bearer {self.user.auth_token}'
        )
        
        # Should not be able to access other user's conversation
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)