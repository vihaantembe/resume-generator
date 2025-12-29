"""
Contract tests for template endpoints.
These tests verify that the API contracts are fulfilled correctly.
"""
import json
import pytest
from django.urls import reverse
from rest_framework.test import APITestCase
from rest_framework import status
from django.contrib.auth import get_user_model
from resume_generator.models import User, Resume, Template


class TemplatesContractTests(APITestCase):
    """Contract tests for template endpoints."""
    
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
            description="A professional template for testing",
            css_styles="body { font-family: Arial; }",
            html_structure="<html><body>{{ content }}</body></html>",
            is_active=True
        )
        
        self.template2 = Template.objects.create(
            name="Creative Template",
            description="A creative template for testing",
            css_styles="body { font-family: Comic Sans; }",
            html_structure="<html><body>{{ content }}</body></html>",
            is_active=True
        )
        
        self.template3 = Template.objects.create(
            name="Premium Template",
            description="A premium template for testing",
            css_styles="body { font-family: Helvetica; }",
            html_structure="<html><body>{{ content }}</body></html>",
            is_active=True,
            is_premium=True
        )
        
        # Create a resume
        self.resume = Resume.objects.create(
            user=self.user,
            template=self.template1,
            title="Test Resume"
        )
    
    def test_template_list_endpoint_exists(self):
        """Test that the template list endpoint exists and is accessible."""
        url = reverse('resume_generator:template_list')
        response = self.client.get(url)
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)
    
    def test_template_list_contract(self):
        """Test contract for listing templates."""
        url = reverse('resume_generator:template_list')
        
        response = self.client.get(url)
        
        # Verify response structure
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        response_data = response.json()
        
        # Check required fields
        self.assertIn('success', response_data)
        self.assertTrue(response_data['success'])
        
        # Check templates data
        self.assertIn('templates', response_data)
        templates = response_data['templates']
        
        # Verify template structure
        self.assertEqual(len(templates), 3)
        
        for template_data in templates:
            self.assertIn('id', template_data)
            self.assertIn('name', template_data)
            self.assertIn('description', template_data)
            self.assertIn('is_premium', template_data)
    
    def test_template_list_filters_active_templates(self):
        """Test that template list only returns active templates."""
        # Create an inactive template
        Template.objects.create(
            name="Inactive Template",
            description="An inactive template",
            css_styles="body { font-family: Arial; }",
            html_structure="<html><body>{{ content }}</body></html>",
            is_active=False
        )
        
        url = reverse('resume_generator:template_list')
        
        response = self.client.get(url)
        
        # Verify response structure
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        response_data = response.json()
        
        # Check only active templates are returned
        templates = response_data['templates']
        template_names = [t['name'] for t in templates]
        
        self.assertIn("Professional Template", template_names)
        self.assertIn("Creative Template", template_names)
        self.assertIn("Premium Template", template_names)
        self.assertNotIn("Inactive Template", template_names)
    
    def test_template_detail_endpoint_exists(self):
        """Test that the template detail endpoint exists and is accessible."""
        url = reverse('resume_generator:template_detail', kwargs={'id': self.template1.id})
        response = self.client.get(url)
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)
    
    def test_template_detail_contract(self):
        """Test contract for retrieving template details."""
        url = reverse('resume_generator:template_detail', kwargs={'id': self.template1.id})
        
        response = self.client.get(url)
        
        # Verify response structure
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        response_data = response.json()
        
        # Check required fields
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
        self.assertEqual(template_data['description'], "A professional template for testing")
        self.assertFalse(template_data['is_premium'])
    
    def test_template_detail_not_found(self):
        """Test that template detail returns 404 for non-existent template."""
        url = reverse('resume_generator:template_detail', kwargs={'id': 'non-existent-id'})
        
        response = self.client.get(url)
        
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)
    
    def test_template_detail_requires_active_template(self):
        """Test that template detail requires active template."""
        # Create an inactive template
        inactive_template = Template.objects.create(
            name="Inactive Template",
            description="An inactive template",
            css_styles="body { font-family: Arial; }",
            html_structure="<html><body>{{ content }}</body></html>",
            is_active=False
        )
        
        url = reverse('resume_generator:template_detail', kwargs={'id': inactive_template.id})
        
        response = self.client.get(url)
        
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)
    
    def test_api_template_detail_endpoint_exists(self):
        """Test that the API template detail endpoint exists and is accessible."""
        url = reverse('resume_generator:api_template_detail', kwargs={'id': self.template1.id})
        response = self.client.get(url)
        
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)
    
    def test_api_template_detail_contract(self):
        """Test contract for retrieving template details via API."""
        url = reverse('resume_generator:api_template_detail', kwargs={'id': self.template1.id})
        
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
        
        # Check template data
        self.assertIn('template', response_data)
        template_data = response_data['template']
        
        # Verify template structure
        self.assertIn('id', template_data)
        self.assertIn('name', template_data)
        self.assertIn('description', template_data)
        self.assertIn('css_styles', template_data)
        self.assertIn('html_structure', template_data)
        self.assertIn('thumbnail', template_data)
        self.assertIn('is_premium', template_data)
        
        # Verify data correctness
        self.assertEqual(template_data['name'], "Professional Template")
        self.assertEqual(template_data['description'], "A professional template for testing")
        self.assertFalse(template_data['is_premium'])
    
    def test_api_template_detail_requires_authentication(self):
        """Test that the API template detail endpoint requires authentication."""
        url = reverse('resume_generator:api_template_detail', kwargs={'id': self.template1.id})
        
        response = self.client.get(url)
        
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)