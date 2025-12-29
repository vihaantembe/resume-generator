"""
Unit tests for the Chat service.
"""

import unittest
from unittest.mock import patch, MagicMock
from django.test import TestCase
from django.contrib.auth.models import User
from resume_generator.services.chat_service import ChatService
from resume_generator.models import Conversation


class ChatServiceTestCase(TestCase):
    """Test case for ChatService."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.user = User.objects.create_user(
            username='testuser',
            password='testpass123'
        )
        self.chat_service = ChatService()
    
    def test_init(self):
        """Test ChatService initialization."""
        self.assertIsNotNone(self.chat_service)
    
    def test_start_conversation(self):
        """Test starting a new conversation."""
        # Start a conversation
        conversation_id = self.chat_service.start_conversation(self.user.id)
        
        # Verify conversation was created
        self.assertIsNotNone(conversation_id)
        self.assertTrue(Conversation.objects.filter(conversation_id=conversation_id).exists())
    
    def test_start_conversation_with_resume(self):
        """Test starting a conversation with a resume."""
        from resume_generator.models import Resume, Template
        template = Template.objects.create(
            name='Professional',
            description='A professional resume template',
            file_path='templates/professional.html'
        )
        resume = Resume.objects.create(
            user=self.user,
            title='Test Resume',
            content='Test content',
            template=template
        )
        
        # Start a conversation with resume
        conversation_id = self.chat_service.start_conversation(
            self.user.id, 
            resume_id=resume.id
        )
        
        # Verify conversation was created with resume
        self.assertIsNotNone(conversation_id)
        conversation = Conversation.objects.get(conversation_id=conversation_id)
        self.assertEqual(conversation.resume, resume)
    
    def test_process_message_initial(self):
        """Test processing the initial message."""
        # Start a conversation
        conversation_id = self.chat_service.start_conversation(self.user.id)
        
        # Process initial message
        response = self.chat_service.process_message(conversation_id, "Hello")
        
        # Verify response
        self.assertIn("name", response.lower())
        self.assertIsInstance(response, str)
    
    def test_process_message_name(self):
        """Test processing a name message."""
        # Start a conversation
        conversation_id = self.chat_service.start_conversation(self.user.id)
        
        # Process initial message
        self.chat_service.process_message(conversation_id, "Hello")
        
        # Process name message
        response = self.chat_service.process_message(conversation_id, "John Doe")
        
        # Verify response
        self.assertIn("email", response.lower())
        self.assertIsInstance(response, str)
    
    def test_process_message_email(self):
        """Test processing an email message."""
        # Start a conversation
        conversation_id = self.chat_service.start_conversation(self.user.id)
        
        # Process initial messages
        self.chat_service.process_message(conversation_id, "Hello")
        self.chat_service.process_message(conversation_id, "John Doe")
        
        # Process email message
        response = self.chat_service.process_message(conversation_id, "john@example.com")
        
        # Verify response
        self.assertIn("phone", response.lower())
        self.assertIsInstance(response, str)
    
    def test_process_message_invalid_conversation(self):
        """Test processing a message with invalid conversation ID."""
        with self.assertRaises(Exception):
            self.chat_service.process_message("invalid_id", "Hello")
    
    def test_get_conversation_history(self):
        """Test retrieving conversation history."""
        # Start a conversation
        conversation_id = self.chat_service.start_conversation(self.user.id)
        
        # Process some messages
        self.chat_service.process_message(conversation_id, "Hello")
        self.chat_service.process_message(conversation_id, "John Doe")
        
        # Get history
        history = self.chat_service.get_conversation_history(conversation_id)
        
        # Verify history
        self.assertIsInstance(history, list)
        self.assertGreater(len(history), 0)
    
    def test_get_conversation_history_invalid(self):
        """Test retrieving history for invalid conversation."""
        with self.assertRaises(Exception):
            self.chat_service.get_conversation_history("invalid_id")
    
    def test_get_next_question(self):
        """Test getting the next question based on context."""
        # Test initial question
        question = self.chat_service._get_next_question({})
        self.assertIn("name", question.lower())
        
        # Test after name
        context = {"name": "John Doe"}
        question = self.chat_service._get_next_question(context)
        self.assertIn("email", question.lower())
        
        # Test after email
        context = {"name": "John Doe", "email": "john@example.com"}
        question = self.chat_service._get_next_question(context)
        self.assertIn("phone", question.lower())
    
    def test_extract_information(self):
        """Test extracting information from user messages."""
        # Test name extraction
        name = self.chat_service._extract_information("My name is John Doe", "name")
        self.assertEqual(name, "John Doe")
        
        # Test email extraction
        email = self.chat_service._extract_information("My email is john@example.com", "email")
        self.assertEqual(email, "john@example.com")
        
        # Test phone extraction
        phone = self.chat_service._extract_information("Call me at 123-456-7890", "phone")
        self.assertEqual(phone, "123-456-7890")
    
    def test_validate_input(self):
        """Test input validation."""
        # Test valid email
        self.assertTrue(self.chat_service._validate_input("john@example.com", "email"))
        
        # Test invalid email
        self.assertFalse(self.chat_service._validate_input("invalid-email", "email"))
        
        # Test valid phone
        self.assertTrue(self.chat_service._validate_input("123-456-7890", "phone"))
        
        # Test invalid phone
        self.assertFalse(self.chat_service._validate_input("123", "phone"))
    
    def test_format_response(self):
        """Test response formatting."""
        response = self.chat_service._format_response("What is your name?", ["John Doe", "Jane Smith"])
        
        self.assertIn("What is your name?", response)
        self.assertIn("John Doe", response)
        self.assertIn("Jane Smith", response)
    
    def test_end_conversation(self):
        """Test ending a conversation."""
        # Start a conversation
        conversation_id = self.chat_service.start_conversation(self.user.id)
        
        # End the conversation
        result = self.chat_service.end_conversation(conversation_id)
        
        # Verify conversation was ended
        self.assertTrue(result)
        
        # Verify conversation is marked as complete
        conversation = Conversation.objects.get(conversation_id=conversation_id)
        self.assertTrue(conversation.is_complete)
    
    def test_end_conversation_invalid(self):
        """Test ending an invalid conversation."""
        with self.assertRaises(Exception):
            self.chat_service.end_conversation("invalid_id")


if __name__ == '__main__':
    unittest.main()