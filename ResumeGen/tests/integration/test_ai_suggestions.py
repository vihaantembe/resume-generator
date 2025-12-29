"""
Integration tests for AI suggestion flow.
These tests verify the complete flow from generating suggestions to applying them.
"""
import json
import pytest
from django.urls import reverse
from rest_framework.test import APITestCase
from rest_framework import status
from django.contrib.auth import get_user_model
from resume_generator.models import User, Resume, Template, Suggestion
from resume_generator.services.ai_service import AIService


class AISuggestionsIntegrationTests(APITestCase):
    """Integration tests for AI suggestion flow."""
    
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
        
        # Create a resume with sample content
        self.resume = Resume.objects.create(
            user=self.user,
            template=self.template,
            title="Test Resume",
            summary="A software developer with experience in web development.",
            experience=[
                {
                    'company': 'Tech Corp',
                    'position': 'Software Developer',
                    'duration': '2020-2023',
                    'description': 'Developed web applications.'
                }
            ],
            skills=['Python', 'JavaScript', 'Django']
        )
    
    def test_complete_suggestion_flow(self):
        """Test complete flow from generating to applying suggestions."""
        # Generate suggestions
        url = reverse('resume_generator:api_suggestions_generate')
        data = {
            'resume_id': str(self.resume.id),
            'sections': ['summary', 'experience'],
            'focus_areas': ['action_verbs', 'quantification']
        }
        
        response = self.client.post(
            url,
            data=json.dumps(data),
            content_type='application/json',
            HTTP_AUTHORIZATION=f'Bearer {self.user.auth_token}'
        )
        
        # Verify suggestions were generated
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        response_data = response.json()
        self.assertTrue(response_data['success'])
        
        suggestions = response_data['suggestions']
        self.assertGreater(len(suggestions), 0)
        
        # Get first suggestion
        suggestion = Suggestion.objects.get(id=suggestions[0]['id'])
        
        # Apply suggestion
        url = reverse('resume_generator:api_suggestion_apply', kwargs={'id': suggestion.id})
        
        response = self.client.put(
            url,
            data=json.dumps({}),
            content_type='application/json',
            HTTP_AUTHORIZATION=f'Bearer {self.user.auth_token}'
        )
        
        # Verify suggestion was applied
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        response_data = response.json()
        self.assertTrue(response_data['success'])
        
        # Refresh suggestion from database
        suggestion.refresh_from_db()
        self.assertTrue(suggestion.is_applied)
        
        # Verify resume was updated
        self.resume.refresh_from_db()
        self.assertNotEqual(self.resume.summary, "A software developer with experience in web development.")
        
        # Verify response contains updated resume info
        self.assertIn('resume', response_data)
        resume_data = response_data['resume']
        self.assertIn('updated_section', resume_data)
        self.assertIn('updated_at', resume_data)
    
    def test_suggestion_with_undo(self):
        """Test applying and then undoing a suggestion."""
        # Generate suggestions
        url = reverse('resume_generator:api_suggestions_generate')
        data = {
            'resume_id': str(self.resume.id),
            'sections': ['summary'],
            'focus_areas': ['clarity']
        }
        
        response = self.client.post(
            url,
            data=json.dumps(data),
            content_type='application/json',
            HTTP_AUTHORIZATION=f'Bearer {self.user.auth_token}'
        )
        
        # Get first suggestion
        response_data = response.json()
        suggestion = Suggestion.objects.get(id=response_data['suggestions'][0]['id'])
        
        # Apply suggestion
        url = reverse('resume_generator:api_suggestion_apply', kwargs={'id': suggestion.id})
        
        response = self.client.put(
            url,
            data=json.dumps({}),
            content_type='application/json',
            HTTP_AUTHORIZATION=f'Bearer {self.user.auth_token}'
        )
        
        # Verify suggestion was applied
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        
        # Undo suggestion
        url = reverse('resume_generator:api_suggestion_undo', kwargs={'id': suggestion.id})
        
        response = self.client.put(
            url,
            data=json.dumps({}),
            content_type='application/json',
            HTTP_AUTHORIZATION=f'Bearer {self.user.auth_token}'
        )
        
        # Verify suggestion was undone
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        
        # Refresh suggestion from database
        suggestion.refresh_from_db()
        self.assertFalse(suggestion.is_applied)
        
        # Verify resume was reverted
        self.resume.refresh_from_db()
        self.assertEqual(self.resume.summary, "A software developer with experience in web development.")
    
    def test_suggestion_with_rejection(self):
        """Test rejecting a suggestion."""
        # Generate suggestions
        url = reverse('resume_generator:api_suggestions_generate')
        data = {
            'resume_id': str(self.resume.id),
            'sections': ['experience'],
            'focus_areas': ['clarity']
        }
        
        response = self.client.post(
            url,
            data=json.dumps(data),
            content_type='application/json',
            HTTP_AUTHORIZATION=f'Bearer {self.user.auth_token}'
        )
        
        # Get first suggestion
        response_data = response.json()
        suggestion = Suggestion.objects.get(id=response_data['suggestions'][0]['id'])
        
        # Reject suggestion
        url = reverse('resume_generator:api_suggestion_reject', kwargs={'id': suggestion.id})
        
        response = self.client.put(
            url,
            data=json.dumps({}),
            content_type='application/json',
            HTTP_AUTHORIZATION=f'Bearer {self.user.auth_token}'
        )
        
        # Verify suggestion was rejected
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        
        # Verify suggestion was deleted
        with self.assertRaises(Suggestion.DoesNotExist):
            Suggestion.objects.get(id=suggestion.id)
    
    def test_suggestion_error_handling(self):
        """Test error handling in suggestion generation."""
        # Create resume without required content
        empty_resume = Resume.objects.create(
            user=self.user,
            template=self.template,
            title="Empty Resume"
        )
        
        # Try to generate suggestions
        url = reverse('resume_generator:api_suggestions_generate')
        data = {
            'resume_id': str(empty_resume.id),
            'sections': ['summary'],
            'focus_areas': ['action_verbs']
        }
        
        response = self.client.post(
            url,
            data=json.dumps(data),
            content_type='application/json',
            HTTP_AUTHORIZATION=f'Bearer {self.user.auth_token}'
        )
        
        # Should handle empty content gracefully
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        response_data = response.json()
        self.assertTrue(response_data['success'])
        
        # Should return empty suggestions list
        self.assertEqual(len(response_data['suggestions']), 0)