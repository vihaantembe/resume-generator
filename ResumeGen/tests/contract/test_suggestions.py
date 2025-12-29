"""
Contract tests for suggestion endpoints.
These tests verify that API contracts are fulfilled correctly.
"""
import json
import pytest
from django.urls import reverse
from rest_framework.test import APITestCase
from rest_framework import status
from django.contrib.auth import get_user_model
from resume_generator.models import User, Resume, Template, Suggestion


class SuggestionsContractTests(APITestCase):
    """Contract tests for suggestion endpoints."""
    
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
        
        # Create a resume
        self.resume = Resume.objects.create(
            user=self.user,
            template=self.template,
            title="Test Resume",
            summary="A test summary for the resume."
        )
        
        # Create a suggestion
        self.suggestion = Suggestion.objects.create(
            resume=self.resume,
            section='summary',
            original_text="A test summary for the resume.",
            suggested_text="An experienced professional with a strong background in software development.",
            explanation="More impactful language with stronger action verbs.",
            confidence_score=0.85,
            suggestion_type='action_verb'
        )
    
    def test_suggestions_generate_endpoint_exists(self):
        """Test that suggestions generate endpoint exists and is accessible."""
        url = reverse('resume_generator:api_suggestions_generate')
        response = self.client.get(url)
        
        self.assertEqual(response.status_code, status.HTTP_405_METHOD_NOT_ALLOWED)
    
    def test_suggestions_generate_contract(self):
        """Test contract for generating suggestions."""
        url = reverse('resume_generator:api_suggestions_generate')
        data = {
            'resume_id': str(self.resume.id),
            'sections': ['summary'],
            'focus_areas': ['action_verbs']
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
        
        # Check suggestions data
        self.assertIn('suggestions', response_data)
        self.assertIn('generated_at', response_data)
        
        # Verify suggestion structure
        suggestions = response_data['suggestions']
        self.assertEqual(len(suggestions), 1)
        
        suggestion = suggestions[0]
        self.assertIn('id', suggestion)
        self.assertIn('section', suggestion)
        self.assertIn('original_text', suggestion)
        self.assertIn('suggested_text', suggestion)
        self.assertIn('explanation', suggestion)
        self.assertIn('confidence_score', suggestion)
        self.assertIn('suggestion_type', suggestion)
        
        # Verify suggestion data
        self.assertEqual(suggestion['section'], 'summary')
        self.assertEqual(suggestion['original_text'], 'A test summary for the resume.')
        self.assertEqual(suggestion['suggested_text'], 'An experienced professional with a strong background in software development.')
    
    def test_suggestions_generate_requires_authentication(self):
        """Test that suggestions generate endpoint requires authentication."""
        url = reverse('resume_generator:api_suggestions_generate')
        data = {
            'resume_id': str(self.resume.id),
            'sections': ['summary']
        }
        
        # Test without authentication
        response = self.client.post(
            url,
            data=json.dumps(data),
            content_type='application/json'
        )
        
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)
    
    def test_suggestions_generate_with_multiple_sections(self):
        """Test generating suggestions for multiple sections."""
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
        
        # Verify response structure
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        response_data = response.json()
        
        # Check suggestions data
        self.assertIn('suggestions', response_data)
        suggestions = response_data['suggestions']
        
        # Should have suggestions for both sections
        self.assertGreaterEqual(len(suggestions), 2)
        
        # Verify section distribution
        sections = set(s['section'] for s in suggestions)
        self.assertEqual(sections, {'summary', 'experience'})
    
    def test_suggestion_apply_endpoint_exists(self):
        """Test that suggestion apply endpoint exists and is accessible."""
        url = reverse('resume_generator:api_suggestion_apply', kwargs={'id': self.suggestion.id})
        response = self.client.get(url)
        
        self.assertEqual(response.status_code, status.HTTP_405_METHOD_NOT_ALLOWED)
    
    def test_suggestion_apply_contract(self):
        """Test contract for applying a suggestion."""
        url = reverse('resume_generator:api_suggestion_apply', kwargs={'id': self.suggestion.id})
        
        response = self.client.put(
            url,
            content_type='application/json',
            HTTP_AUTHORIZATION=f'Bearer {self.user.auth_token}'
        )
        
        # Verify response structure
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        response_data = response.json()
        
        # Check required fields
        self.assertIn('success', response_data)
        self.assertTrue(response_data['success'])
        
        # Check resume data
        self.assertIn('resume', response_data)
        resume_data = response_data['resume']
        
        # Check suggestion data
        self.assertIn('suggestion', response_data)
        suggestion_data = response_data['suggestion']
        
        # Verify suggestion was applied
        self.suggestion.refresh_from_db()
        self.assertTrue(self.suggestion.is_applied)
        
        # Verify resume was updated
        self.resume.refresh_from_db()
        self.assertEqual(self.resume.summary, self.suggestion.suggested_text)
        
        # Verify response structure
        self.assertIn('updated_section', resume_data)
        self.assertIn('updated_at', resume_data)
        self.assertEqual(resume_data['updated_section'], 'summary')
    
    def test_suggestion_apply_requires_authentication(self):
        """Test that suggestion apply endpoint requires authentication."""
        url = reverse('resume_generator:api_suggestion_apply', kwargs={'id': self.suggestion.id})
        
        # Test without authentication
        response = self.client.put(url)
        
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)
    
    def test_suggestion_apply_requires_ownership(self):
        """Test that suggestion apply requires ownership of resume."""
        # Create another user
        other_user = User.objects.create_user(
            username='otheruser',
            email='other@example.com',
            password='testpass123'
        )
        
        # Create a resume for other user
        other_resume = Resume.objects.create(
            user=other_user,
            template=self.template,
            title="Other User Resume"
        )
        
        # Create a suggestion for other user's resume
        other_suggestion = Suggestion.objects.create(
            resume=other_resume,
            section='summary',
            original_text="Other summary",
            suggested_text="Improved summary",
            explanation="Better wording",
            confidence_score=0.8,
            suggestion_type='clarity'
        )
        
        # Try to apply other user's suggestion
        url = reverse('resume_generator:api_suggestion_apply', kwargs={'id': other_suggestion.id})
        
        response = self.client.put(
            url,
            content_type='application/json',
            HTTP_AUTHORIZATION=f'Bearer {self.user.auth_token}'
        )
        
        # Should not be able to apply suggestion to other user's resume
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)
        response_data = response.json()
        self.assertFalse(response_data['success'])
    
    def test_suggestion_undo_endpoint_exists(self):
        """Test that suggestion undo endpoint exists and is accessible."""
        url = reverse('resume_generator:api_suggestion_undo', kwargs={'id': self.suggestion.id})
        response = self.client.get(url)
        
        self.assertEqual(response.status_code, status.HTTP_405_METHOD_NOT_ALLOWED)
    
    def test_suggestion_undo_contract(self):
        """Test contract for undoing a suggestion."""
        # First apply the suggestion
        self.suggestion.is_applied = True
        self.suggestion.save()
        
        # Get original resume summary
        original_summary = self.resume.summary
        
        # Apply suggestion
        self.resume.summary = self.suggestion.suggested_text
        self.resume.save()
        
        url = reverse('resume_generator:api_suggestion_undo', kwargs={'id': self.suggestion.id})
        
        response = self.client.put(
            url,
            content_type='application/json',
            HTTP_AUTHORIZATION=f'Bearer {self.user.auth_token}'
        )
        
        # Verify response structure
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        response_data = response.json()
        
        # Check required fields
        self.assertIn('success', response_data)
        self.assertTrue(response_data['success'])
        
        # Check resume data
        self.assertIn('resume', response_data)
        resume_data = response_data['resume']
        
        # Check suggestion data
        self.assertIn('suggestion', response_data)
        suggestion_data = response_data['suggestion']
        
        # Verify suggestion was undone
        self.suggestion.refresh_from_db()
        self.assertFalse(self.suggestion.is_applied)
        
        # Verify resume was reverted
        self.resume.refresh_from_db()
        self.assertEqual(self.resume.summary, original_summary)
        
        # Verify response structure
        self.assertIn('updated_section', resume_data)
        self.assertIn('updated_at', resume_data)
        self.assertEqual(resume_data['updated_section'], 'summary')
    
    def test_suggestion_undo_requires_applied_suggestion(self):
        """Test that undo endpoint requires an applied suggestion."""
        # Create a new suggestion that's not applied
        new_suggestion = Suggestion.objects.create(
            resume=self.resume,
            section='experience',
            original_text="Original experience",
            suggested_text="Improved experience",
            explanation="Better wording",
            confidence_score=0.8,
            suggestion_type='clarity',
            is_applied=False
        )
        
        url = reverse('resume_generator:api_suggestion_undo', kwargs={'id': new_suggestion.id})
        
        response = self.client.put(
            url,
            content_type='application/json',
            HTTP_AUTHORIZATION=f'Bearer {self.user.auth_token}'
        )
        
        # Should return error for unapplied suggestion
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        response_data = response.json()
        self.assertFalse(response_data['success'])
        self.assertEqual(response_data['error']['code'], 'SUGGESTION_NOT_APPLIED')
    
    def test_suggestion_reject_endpoint_exists(self):
        """Test that suggestion reject endpoint exists and is accessible."""
        url = reverse('resume_generator:api_suggestion_reject', kwargs={'id': self.suggestion.id})
        response = self.client.get(url)
        
        self.assertEqual(response.status_code, status.HTTP_405_METHOD_NOT_ALLOWED)
    
    def test_suggestion_reject_contract(self):
        """Test contract for rejecting a suggestion."""
        url = reverse('resume_generator:api_suggestion_reject', kwargs={'id': self.suggestion.id})
        
        response = self.client.put(
            url,
            content_type='application/json',
            HTTP_AUTHORIZATION=f'Bearer {self.user.auth_token}'
        )
        
        # Verify response structure
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        response_data = response.json()
        
        # Check required fields
        self.assertIn('success', response_data)
        self.assertTrue(response_data['success'])
        
        # Verify message
        self.assertIn('message', response_data)
        self.assertEqual(response_data['message'], 'Suggestion rejected')
        
        # Verify suggestion was deleted
        with self.assertRaises(Suggestion.DoesNotExist):
            Suggestion.objects.get(id=self.suggestion.id)