"""
Integration tests for chat flow.
These tests verify the complete user journey through the chat interface.
"""
import json
import pytest
from django.urls import reverse
from django.contrib.auth import get_user_model
from rest_framework.test import APITestCase
from rest_framework import status
from resume_generator.models import User, Resume, Template, Conversation
from resume_generator.services.chat_service import ChatService


class ChatFlowIntegrationTests(APITestCase):
    """Integration tests for complete chat flow."""
    
    def setUp(self):
        """Set up test data."""
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123'
        )
        
        # Create a default template
        self.template = Template.objects.create(
            name="Default Template",
            description="A default template for testing",
            css_styles="body { font-family: Arial; }",
            html_structure="<html><body>{{ content }}</body></html>",
            is_active=True
        )
        
        # Create initial resume
        self.resume = Resume.objects.create(
            user=self.user,
            template=self.template,
            title="Test Resume"
        )
    
    def test_complete_chat_flow(self):
        """Test the complete chat flow from start to finish."""
        # Start a chat conversation
        url = reverse('resume_generator:api_chat_start')
        data = {
            'resume_title': 'Integration Test Resume'
        }
        
        response = self.client.post(
            url,
            data=json.dumps(data),
            content_type='application/json',
            HTTP_AUTHORIZATION=f'Bearer {self.user.auth_token}'
        )
        
        # Verify conversation started
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        response_data = response.json()
        conversation_id = response_data['conversation_id']
        
        # Get the welcome message
        message = response_data['message']
        self.assertEqual(message['type'], 'bot')
        self.assertIn('Welcome', message['content'])
        
        # Initialize chat service for testing
        chat_service = ChatService()
        
        # Simulate the complete chat flow
        test_flow = [
            {
                'user_message': 'John Doe',
                'expected_step': 'personal_info_contact',
                'expected_response': 'Thanks, John! Now what\'s your email address and phone number?',
                'resume_update': {
                    'personal_info': {'name': 'John Doe'}
                }
            },
            {
                'user_message': 'john@example.com, (555) 123-4567',
                'expected_step': 'personal_info_location',
                'expected_response': 'Great! Finally, what\'s your location (city, state)?',
                'resume_update': {
                    'personal_info': {
                        'name': 'John Doe',
                        'email': 'john@example.com',
                        'phone': '(555) 123-4567'
                    }
                }
            },
            {
                'user_message': 'New York, NY',
                'expected_step': 'summary',
                'expected_response': 'Perfect! Now let\'s work on your professional summary. In 2-3 sentences, describe your professional background and key strengths.',
                'resume_update': {
                    'personal_info': {
                        'name': 'John Doe',
                        'email': 'john@example.com',
                        'phone': '(555) 123-4567',
                        'location': 'New York, NY'
                    }
                }
            },
            {
                'user_message': 'Experienced software developer with 5 years of experience building web applications.',
                'expected_step': 'experience_company',
                'expected_response': 'Great! Now let\'s add your work experience. What\'s the name of the company you worked at?',
                'resume_update': {
                    'summary': 'Experienced software developer with 5 years of experience building web applications.'
                }
            },
            {
                'user_message': 'Tech Corp',
                'expected_step': 'experience_position',
                'expected_response': 'Thanks! What was your position/title at Tech Corp?',
                'resume_update': {
                    'experience': [{
                        'company': 'Tech Corp',
                        'position': 'Software Developer',
                        'duration': '2020-2023',
                        'description': 'Developed and maintained web applications using modern technologies.'
                    }]
                }
            },
            {
                'user_message': 'Senior Software Developer',
                'expected_step': 'experience_duration',
                'expected_response': 'Perfect! When did you work there? (e.g., 2020-2023 or Jan 2020 - Dec 2022)',
                'resume_update': {
                    'experience': [{
                        'company': 'Tech Corp',
                        'position': 'Senior Software Developer',
                        'duration': '2020-2023',
                        'description': 'Developed and maintained web applications using modern technologies.'
                    }]
                }
            },
            {
                'user_message': 'Led a team of 5 developers to build scalable microservices.',
                'expected_step': 'experience_description',
                'expected_response': 'Excellent! Now describe your key responsibilities and achievements at this position.',
                'resume_update': {
                    'experience': [{
                        'company': 'Tech Corp',
                        'position': 'Senior Software Developer',
                        'duration': '2020-2023',
                        'description': 'Led a team of 5 developers to build scalable microservices.'
                    }]
                }
            },
            {
                'user_message': 'no',
                'expected_step': 'more_experience',
                'expected_response': 'Let\'s continue with your education.',
                'resume_update': {
                    'experience': [{
                        'company': 'Tech Corp',
                        'position': 'Senior Software Developer',
                        'duration': '2020-2023',
                        'description': 'Led a team of 5 developers to build scalable microservices.'
                    }]
                }
            },
            {
                'user_message': 'University of Technology',
                'expected_step': 'education_institution',
                'expected_response': 'Great! What degree did you earn at University of Technology?',
                'resume_update': {
                    'education': [{
                        'institution': 'University of Technology',
                        'degree': 'Bachelor of Science',
                        'duration': '2016-2020'
                    }]
                }
            },
            {
                'user_message': 'Computer Science',
                'expected_step': 'education_degree',
                'expected_response': 'When did you attend? (e.g., 2016-2020)',
                'resume_update': {
                    'education': [{
                        'institution': 'University of Technology',
                        'degree': 'Bachelor of Science in Computer Science',
                        'duration': '2016-2020'
                    }]
                }
            },
            {
                'user_message': '2016-2020',
                'expected_step': 'education_duration',
                'expected_response': 'Great! Do you have more education to add? (yes/no)',
                'resume_update': {
                    'education': [{
                        'institution': 'University of Technology',
                        'degree': 'Bachelor of Science in Computer Science',
                        'duration': '2016-2020'
                    }]
                }
            },
            {
                'user_message': 'no',
                'expected_step': 'more_education',
                'expected_response': 'Now let\'s add your skills. List your key technical and professional skills, separated by commas.',
                'resume_update': {
                    'education': [{
                        'institution': 'University of Technology',
                        'degree': 'Bachelor of Science in Computer Science',
                        'duration': '2016-2020'
                    }]
                }
            },
            {
                'user_message': 'Python, Django, JavaScript, React, PostgreSQL, Git',
                'expected_step': 'projects',
                'expected_response': 'Great! Finally, tell me about any notable projects you\'d like to include in your resume.',
                'resume_update': {
                    'skills': ['Python', 'Django', 'JavaScript', 'React', 'PostgreSQL', 'Git']
                }
            },
            {
                'user_message': 'Built an e-commerce platform with Django and React',
                'expected_step': 'review',
                'expected_response': 'Excellent! I\'ve collected all your information. Would you like to review your resume before we finish? (yes/no)',
                'resume_update': {
                    'projects': [{
                        'name': 'E-commerce Platform',
                        'description': 'Built an e-commerce platform with Django and React'
                    }]
                }
            },
            {
                'user_message': 'yes',
                'expected_step': 'completed',
                'expected_response': 'Perfect! Your resume is now complete. You can edit it, apply different templates, and export it in various formats.',
                'resume_update': {}
            }
        ]
        
        # Get the conversation object
        conversation = Conversation.objects.get(id=conversation_id)
        
        # Process each step in the flow
        for step in test_flow:
            # Send user message
            url = reverse('resume_generator:api_chat_message')
            data = {
                'conversation_id': conversation_id,
                'message': step['user_message']
            }
            
            response = self.client.post(
                url,
                data=json.dumps(data),
                content_type='application/json',
                HTTP_AUTHORIZATION=f'Bearer {self.user.auth_token}'
            )
            
            # Verify response
            self.assertEqual(response.status_code, status.HTTP_200_OK)
            response_data = response.json()
            self.assertTrue(response_data['success'])
            
            # Verify bot response
            message = response_data['message']
            self.assertEqual(message['type'], 'bot')
            self.assertIn(step['expected_response'], message['content'])
            
            # Verify current step
            self.assertEqual(response_data['current_step'], step['expected_step'])
            
            # Verify resume update if provided
            if 'resume_update' in step:
                self.assertIn('resume_update', response_data)
                resume_update = response_data['resume_update']
                
                # Refresh conversation from database
                conversation.refresh_from_db()
                
                # Check if resume was updated correctly
                for section, data in step['resume_update'].items():
                    if hasattr(self.resume, section):
                        self.assertEqual(getattr(self.resume, section), data)
                    else:
                        # For JSON fields
                        current_data = getattr(self.resume, section)
                        self.assertEqual(current_data, data)
            
            # Update conversation for next iteration
            conversation.current_step = step['expected_step']
            conversation.save()
        
        # Verify conversation is marked as completed
        conversation.refresh_from_db()
        self.assertTrue(conversation.is_completed)
        
        # Verify final resume state
        self.resume.refresh_from_db()
        self.assertEqual(self.resume.personal_info.get('name'), 'John Doe')
        self.assertEqual(self.resume.personal_info.get('email'), 'john@example.com')
        self.assertEqual(self.resume.personal_info.get('phone'), '(555) 123-4567')
        self.assertEqual(self.resume.personal_info.get('location'), 'New York, NY')
        self.assertEqual(self.resume.summary, 'Experienced software developer with 5 years of experience building web applications.')
        self.assertEqual(len(self.resume.experience), 1)
        self.assertEqual(self.resume.experience[0]['company'], 'Tech Corp')
        self.assertEqual(self.resume.experience[0]['position'], 'Senior Software Developer')
        self.assertEqual(self.resume.experience[0]['duration'], '2020-2023')
        self.assertEqual(self.resume.experience[0]['description'], 'Led a team of 5 developers to build scalable microservices.')
        self.assertEqual(len(self.resume.education), 1)
        self.assertEqual(self.resume.education[0]['institution'], 'University of Technology')
        self.assertEqual(self.resume.education[0]['degree'], 'Bachelor of Science in Computer Science')
        self.assertEqual(self.resume.education[0]['duration'], '2016-2020')
        self.assertEqual(len(self.resume.skills), 6)
        self.assertIn('Python', self.resume.skills)
        self.assertIn('Django', self.resume.skills)
        self.assertEqual(len(self.resume.projects), 1)
        self.assertEqual(self.resume.projects[0]['name'], 'E-commerce Platform')
        self.assertEqual(self.resume.projects[0]['description'], 'Built an e-commerce platform with Django and React')
    
    def test_chat_flow_handles_errors_gracefully(self):
        """Test that chat flow handles errors gracefully."""
        # Start a chat conversation
        url = reverse('resume_generator:api_chat_start')
        data = {
            'resume_title': 'Error Test Resume'
        }
        
        response = self.client.post(
            url,
            data=json.dumps(data),
            content_type='application/json',
            HTTP_AUTHORIZATION=f'Bearer {self.user.auth_token}'
        )
        
        # Verify conversation started
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        response_data = response.json()
        conversation_id = response_data['conversation_id']
        
        # Send an invalid message (empty)
        url = reverse('resume_generator:api_chat_message')
        data = {
            'conversation_id': conversation_id,
            'message': ''  # Empty message
        }
        
        response = self.client.post(
            url,
            data=json.dumps(data),
            content_type='application/json',
            HTTP_AUTHORIZATION=f'Bearer {self.user.auth_token}'
        )
        
        # Verify error handling
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        response_data = response.json()
        self.assertFalse(response_data['success'])
        self.assertIn('error', response_data)
        self.assertEqual(response_data['error']['code'], 'CHAT_MESSAGE_ERROR')
    
    def test_chat_history_returns_complete_flow(self):
        """Test that chat history returns the complete conversation."""
        # Start a chat conversation
        url = reverse('resume_generator:api_chat_start')
        data = {
            'resume_title': 'History Test Resume'
        }
        
        response = self.client.post(
            url,
            data=json.dumps(data),
            content_type='application/json',
            HTTP_AUTHORIZATION=f'Bearer {self.user.auth_token}'
        )
        
        # Get conversation ID
        response_data = response.json()
        conversation_id = response_data['conversation_id']
        
        # Send a few messages
        chat_service = ChatService()
        conversation = Conversation.objects.get(id=conversation_id)
        
        # Send a message and get response
        url = reverse('resume_generator:api_chat_message')
        data = {
            'conversation_id': conversation_id,
            'message': 'Test message'
        }
        
        self.client.post(
            url,
            data=json.dumps(data),
            content_type='application/json',
            HTTP_AUTHORIZATION=f'Bearer {self.user.auth_token}'
        )
        
        # Get chat history
        url = reverse('resume_generator:api_chat_history', kwargs={'conversation_id': conversation_id})
        
        response = self.client.get(
            url,
            HTTP_AUTHORIZATION=f'Bearer {self.user.auth_token}'
        )
        
        # Verify history contains all messages
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        response_data = response.json()
        self.assertTrue(response_data['success'])
        
        conversation_data = response_data['conversation']
        self.assertIn('messages', conversation_data)
        
        # Should have at least 3 messages (welcome, user, bot)
        self.assertGreaterEqual(len(conversation_data['messages']), 3)
        
        # Verify message structure
        for message in conversation_data['messages']:
            self.assertIn('id', message)
            self.assertIn('type', message)
            self.assertIn('content', message)
            self.assertIn('timestamp', message)