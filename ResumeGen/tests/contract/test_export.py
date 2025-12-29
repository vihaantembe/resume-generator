"""
Contract tests for export endpoints.
These tests verify that the API contracts are fulfilled correctly.
"""
import json
import pytest
from django.urls import reverse
from rest_framework.test import APITestCase
from rest_framework import status
from django.contrib.auth import get_user_model
from resume_generator.models import User, Resume, Template, Export


class ExportContractTests(APITestCase):
    """Contract tests for export endpoints."""
    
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
    
    def test_export_pdf_endpoint_exists(self):
        """Test that the PDF export endpoint exists and is accessible."""
        url = reverse('resume_generator:api_export_pdf')
        response = self.client.get(url)
        
        self.assertEqual(response.status_code, status.HTTP_405_METHOD_NOT_ALLOWED)
    
    def test_export_pdf_contract(self):
        """Test contract for PDF export."""
        url = reverse('resume_generator:api_export_pdf')
        data = {
            'resume_id': str(self.resume.id),
            'options': {
                'page_size': 'letter',
                'margin_size': 'normal',
                'include_contact_info': True,
                'include_summary': True,
                'include_projects': True,
                'file_name': 'test-resume'
            }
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
        
        # Check export data
        self.assertIn('download_url', response_data)
        self.assertIn('file_size', response_data)
        self.assertIn('expires_at', response_data)
        
        # Verify download URL format
        self.assertTrue(response_data['download_url'].startswith('/download/'))
        self.assertIn('test-resume.pdf', response_data['download_url'])
    
    def test_export_pdf_requires_authentication(self):
        """Test that PDF export requires authentication."""
        url = reverse('resume_generator:api_export_pdf')
        data = {
            'resume_id': str(self.resume.id),
            'options': {}
        }
        
        response = self.client.post(
            url,
            data=json.dumps(data),
            content_type='application/json'
        )
        
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)
    
    def test_export_word_endpoint_exists(self):
        """Test that the Word export endpoint exists and is accessible."""
        url = reverse('resume_generator:api_export_word')
        response = self.client.get(url)
        
        self.assertEqual(response.status_code, status.HTTP_405_METHOD_NOT_ALLOWED)
    
    def test_export_word_contract(self):
        """Test contract for Word export."""
        url = reverse('resume_generator:api_export_word')
        data = {
            'resume_id': str(self.resume.id),
            'options': {
                'page_size': 'A4',
                'margin_size': 'narrow',
                'include_contact_info': True,
                'include_summary': True,
                'include_projects': False,
                'file_name': 'test-resume'
            }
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
        
        # Check export data
        self.assertIn('download_url', response_data)
        self.assertIn('file_size', response_data)
        self.assertIn('expires_at', response_data)
        
        # Verify download URL format
        self.assertTrue(response_data['download_url'].startswith('/download/'))
        self.assertIn('test-resume.docx', response_data['download_url'])
    
    def test_export_word_requires_authentication(self):
        """Test that Word export requires authentication."""
        url = reverse('resume_generator:api_export_word')
        data = {
            'resume_id': str(self.resume.id),
            'options': {}
        }
        
        response = self.client.post(
            url,
            data=json.dumps(data),
            content_type='application/json'
        )
        
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)
    
    def test_export_history_endpoint_exists(self):
        """Test that the export history endpoint exists and is accessible."""
        url = reverse('resume_generator:api_exports_history')
        response = self.client.get(url)
        
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)
    
    def test_export_history_contract(self):
        """Test contract for export history."""
        url = reverse('resume_generator:api_exports_history')
        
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
        
        # Check exports data
        self.assertIn('exports', response_data)
        exports = response_data['exports']
        
        # Verify export structure
        for export_data in exports:
            self.assertIn('id', export_data)
            self.assertIn('format', export_data)
            self.assertIn('file_name', export_data)
            self.assertIn('file_size', export_data)
            self.assertIn('download_count', export_data)
            self.assertIn('created_at', export_data)
            self.assertIn('expires_at', export_data)
    
    def test_export_history_requires_authentication(self):
        """Test that export history requires authentication."""
        url = reverse('resume_generator:api_exports_history')
        
        response = self.client.get(url)
        
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)
    
    def test_export_delete_endpoint_exists(self):
        """Test that the export delete endpoint exists and is accessible."""
        # Create an export
        export = Export.objects.create(
            resume=self.resume,
            user=self.user,
            format='pdf',
            file_path='exports/test-resume.pdf',
            file_size=12345
        )
        
        url = reverse('resume_generator:api_export_delete', kwargs={'id': export.id})
        response = self.client.get(url)
        
        self.assertEqual(response.status_code, status.HTTP_405_METHOD_NOT_ALLOWED)
    
    def test_export_delete_contract(self):
        """Test contract for deleting an export."""
        url = reverse('resume_generator:api_export_delete', kwargs={'id': export.id})
        
        response = self.client.delete(
            url,
            HTTP_AUTHORIZATION=f'Bearer {self.user.auth_token}'
        )
        
        # Verify response structure
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        response_data = response.json()
        
        # Check required fields
        self.assertIn('success', response_data)
        self.assertTrue(response_data['success'])
        
        # Check message
        self.assertIn('message', response_data)
        self.assertEqual(response_data['message'], 'Export deleted successfully')
    
    def test_export_delete_requires_authentication(self):
        """Test that export delete requires authentication."""
        url = reverse('resume_generator:api_export_delete', kwargs={'id': export.id})
        
        response = self.client.delete(url)
        
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)
    
    def test_export_delete_requires_ownership(self):
        """Test that export delete requires ownership."""
        # Create another user
        other_user = User.objects.create_user(
            username='otheruser',
            email='other@example.com',
            password='testpass123'
        )
        
        # Try to delete export as other user
        response = self.client.delete(
            url,
            HTTP_AUTHORIZATION=f'Bearer {other_user.auth_token}'
        )
        
        # Should not be able to delete
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)