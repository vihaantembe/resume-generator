"""
Integration tests for template application flow.
These tests verify the complete flow from selecting to applying templates.
"""
import json
import pytest
from django.urls import reverse
from rest_framework.test import APITestCase
from rest_framework import status
from django.contrib.auth import get_user_model
from resume_generator.models import User, Resume, Template


class TemplateIntegrationTests(APITestCase):
    """Integration tests for template application flow."""
    
    def setUp(self):
        """Set up test data."""
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123'
        )
        
        # Create templates
        self.template1 = Template.objects.create(
            name="Professional Template",
            description="A professional template",
            css_styles="body { font-family: Arial; }",
            html_structure="<html><body>{{ content }}</body></html>",
            is_active=True
        )
        
        self.template2 = Template.objects.create(
            name="Creative Template",
            description="A creative template",
            css_styles="body { font-family: Comic Sans; }",
            html_structure="<html><body>{{ content }}</body></html>",
            is_active=True
        )
        
        # Create a resume
        self.resume = Resume.objects.create(
            user=self.user,
            template=self.template1,
            title="Test Resume",
            summary="A test summary"
        )
    
    def test_template_application_flow(self):
        """Test complete flow from selecting to applying a template."""
        # Apply template2 to resume
        url = reverse('resume_generator:apply_template', kwargs={
            'resume_id': self.resume.id,
            'template_id': self.template2.id
        })
        
        response = self.client.post(url)
        
        # Verify redirect
        self.assertEqual(response.status_code, status.HTTP_302_FOUND)
        
        # Verify template was applied
        self.resume.refresh_from_db()
        self.assertEqual(self.resume.template, self.template2)
        
        # Verify redirect URL
        self.assertIn('resume_preview', response.url)
    
    def test_template_preview_endpoint(self):
        """Test template preview API endpoint."""
        url = reverse('resume_generator:api_template_detail', kwargs={'id': self.template1.id})
        
        response = self.client.get(url)
        
        # Verify response structure
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        response_data = response.json()
        
        self.assertIn('success', response_data)
        self.assertTrue(response_data['success'])
        
        # Check template data
        self.assertIn('template', response_data)
        template_data = response_data['template']
        
        # Verify template structure
        self.assertIn('id', template_data)
        self.assertIn('name', template_data)
        self.assertIn('description', template_data)
        self.assertIn('css_styles', template_data)
        self.assertIn('html_structure', template_data)
        self.assertIn('is_premium', template_data)
        
        # Verify data correctness
        self.assertEqual(template_data['name'], "Professional Template")
        self.assertEqual(template_data['description'], "A professional template")
        self.assertFalse(template_data['is_premium'])
    
    def test_template_preview_requires_authentication(self):
        """Test that template preview requires authentication."""
        url = reverse('resume_generator:api_template_detail', kwargs={'id': self.template1.id})
        
        response = self.client.get(url)
        
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)
    
    def test_template_preview_not_found(self):
        """Test that template preview returns 404 for non-existent template."""
        url = reverse('resume_generator:api_template_detail', kwargs={'id': 'non-existent-id'})
        
        response = self.client.get(url)
        
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)
    
    def test_resume_preview_endpoint(self):
        """Test resume preview API endpoint."""
        url = reverse('resume_generator:api_resume_preview', kwargs={'id': self.resume.id})
        
        response = self.client.get(url)
        
        # Verify response structure
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        response_data = response.json()
        
        self.assertIn('success', response_data)
        self.assertTrue(response_data['success'])
        
        # Check HTML content
        self.assertIn('html', response_data)
        html = response_data['html']
        
        # Verify HTML contains resume content
        self.assertIn(self.resume.title, html)
        self.assertIn(self.resume.summary, html)
    
    def test_resume_preview_requires_authentication(self):
        """Test that resume preview requires authentication."""
        url = reverse('resume_generator:api_resume_preview', kwargs={'id': self.resume.id})
        
        response = self.client.get(url)
        
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)
    
    def test_resume_preview_not_found(self):
        """Test that resume preview returns 404 for non-existent resume."""
        url = reverse('resume_generator:api_resume_preview', kwargs={'id': 'non-existent-id'})
        
        response = self.client.get(url)
        
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)