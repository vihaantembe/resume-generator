"""
Integration tests for export functionality.
These tests verify the complete flow from generating to downloading exports.
"""
import json
import pytest
from django.urls import reverse
from rest_framework.test import APITestCase
from rest_framework import status
from django.contrib.auth import get_user_model
from django.utils import timezone
from resume_generator.models import User, Resume, Template, Export
from resume_generator.services.export_service import ExportService


class ExportIntegrationTests(APITestCase):
    """Integration tests for export functionality."""
    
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
        
        # Create a resume with complete content
        self.resume = Resume.objects.create(
            user=self.user,
            template=self.template,
            title="Test Resume",
            summary="A software developer with 5 years of experience.",
            personal_info={
                'name': 'John Doe',
                'email': 'john@example.com',
                'phone': '(555) 123-4567',
                'location': 'New York, NY'
            },
            experience=[
                {
                    'company': 'Tech Corp',
                    'position': 'Software Developer',
                    'duration': '2020-2023',
                    'description': 'Developed and maintained web applications using modern technologies.'
                }
            ],
            skills=['Python', 'Django', 'JavaScript', 'React'],
            projects=[
                {
                    'name': 'E-commerce Platform',
                    'description': 'Built an e-commerce platform with Django and React.'
                }
            ]
        )
    
    def test_complete_pdf_export_flow(self):
        """Test complete flow from generating to downloading PDF export."""
        # Generate PDF export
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
        
        self.assertIn('success', response_data)
        self.assertTrue(response_data['success'])
        
        # Check export data
        self.assertIn('download_url', response_data)
        self.assertIn('file_size', response_data)
        self.assertIn('expires_at', response_data)
        
        # Verify export was created
        export = Export.objects.get(resume=self.resume, format='pdf')
        self.assertIsNotNone(export)
        self.assertEqual(export.format, 'pdf')
        self.assertEqual(export.file_size, response_data['file_size'])
        
        # Verify download URL
        self.assertTrue(response_data['download_url'].startswith('/download/'))
        self.assertIn('test-resume.pdf', response_data['download_url'])
        
        # Test download
        download_response = self.client.get(response_data['download_url'])
        self.assertEqual(download_response.status_code, status.HTTP_200_OK)
        self.assertEqual(download_response['Content-Type'], 'application/pdf')
    
    def test_complete_word_export_flow(self):
        """Test complete flow from generating to downloading Word export."""
        # Generate Word export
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
        
        self.assertIn('success', response_data)
        self.assertTrue(response_data['success'])
        
        # Check export data
        self.assertIn('download_url', response_data)
        self.assertIn('file_size', response_data)
        self.assertIn('expires_at', response_data)
        
        # Verify export was created
        export = Export.objects.get(resume=self.resume, format='docx')
        self.assertIsNotNone(export)
        self.assertEqual(export.format, 'docx')
        self.assertEqual(export.file_size, response_data['file_size'])
        
        # Verify download URL
        self.assertTrue(response_data['download_url'].startswith('/download/'))
        self.assertIn('test-resume.docx', response_data['download_url'])
        
        # Test download
        download_response = self.client.get(response_data['download_url'])
        self.assertEqual(download_response.status_code, status.HTTP_200_OK)
        self.assertEqual(download_response['Content-Type'], 'application/vnd.openxmlformats-officedocument.wordprocessingml.document')
    
    def test_export_history_flow(self):
        """Test export history tracking."""
        # Generate a few exports
        exports = []
        
        for i in range(3):
            export = Export.objects.create(
                resume=self.resume,
                user=self.user,
                format='pdf' if i % 2 == 0 else 'docx',
                file_path=f'exports/test-resume-{i}.{"pdf" if i % 2 == 0 else "docx"}',
                file_size=1000 + i * 100,
                expires_at=timezone.now() + timezone.timedelta(hours=24)
            )
            exports.append(export)
        
        # Get export history
        url = reverse('resume_generator:api_exports_history')
        
        response = self.client.get(
            url,
            HTTP_AUTHORIZATION=f'Bearer {self.user.auth_token}'
        )
        
        # Verify response structure
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        response_data = response.json()
        
        self.assertIn('success', response_data)
        self.assertTrue(response_data['success'])
        
        # Check exports data
        self.assertIn('exports', response_data)
        response_exports = response_data['exports']
        
        self.assertEqual(len(response_exports), 3)
        
        # Verify export structure
        for i, export_data in enumerate(response_exports):
            db_export = exports[i]
            
            self.assertIn('id', export_data)
            self.assertIn('format', export_data)
            self.assertIn('file_name', export_data)
            self.assertIn('file_size', export_data)
            self.assertIn('download_count', export_data)
            self.assertIn('created_at', export_data)
            self.assertIn('expires_at', export_data)
            
            # Verify data matches database
            self.assertEqual(export_data['format'], db_export.format)
            self.assertEqual(export_data['file_size'], db_export.file_size)
    
    def test_export_delete_flow(self):
        """Test export deletion flow."""
        # Create an export
        export = Export.objects.create(
            resume=self.resume,
            user=self.user,
            format='pdf',
            file_path='exports/test-resume.pdf',
            file_size=12345,
            expires_at=timezone.now() + timezone.timedelta(hours=24)
        )
        
        # Delete the export
        url = reverse('resume_generator:api_export_delete', kwargs={'id': export.id})
        
        response = self.client.delete(
            url,
            HTTP_AUTHORIZATION=f'Bearer {self.user.auth_token}'
        )
        
        # Verify response structure
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        response_data = response.json()
        
        self.assertIn('success', response_data)
        self.assertTrue(response_data['success'])
        
        # Verify message
        self.assertIn('message', response_data)
        self.assertEqual(response_data['message'], 'Export deleted successfully')
        
        # Verify export was deleted
        with self.assertRaises(Export.DoesNotExist):
            Export.objects.get(id=export.id)
    
    def test_export_with_custom_options(self):
        """Test export with custom options."""
        # Generate PDF export with custom options
        url = reverse('resume_generator:api_export_pdf')
        data = {
            'resume_id': str(self.resume.id),
            'options': {
                'page_size': 'A4',
                'margin_size': 'wide',
                'include_contact_info': False,
                'include_summary': False,
                'include_projects': False,
                'file_name': 'custom-resume'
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
        
        self.assertIn('success', response_data)
        self.assertTrue(response_data['success'])
        
        # Verify export was created with custom options
        export = Export.objects.get(resume=self.resume, format='pdf')
        self.assertIsNotNone(export)
        self.assertEqual(export.file_size, response_data['file_size'])
        
        # Verify file name
        self.assertIn('custom-resume.pdf', export.file_path)
    
    def test_export_error_handling(self):
        """Test error handling in export service."""
        # Create a resume without required content
        empty_resume = Resume.objects.create(
            user=self.user,
            template=self.template,
            title="Empty Resume"
        )
        
        # Try to export
        url = reverse('resume_generator:api_export_pdf')
        data = {
            'resume_id': str(empty_resume.id),
            'options': {}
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
        
        self.assertIn('success', response_data)
        self.assertTrue(response_data['success'])
        
        # Should still create export even with empty content
        export = Export.objects.get(resume=empty_resume, format='pdf')
        self.assertIsNotNone(export)