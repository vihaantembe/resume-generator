"""
Unit tests for the Export service.
"""

import unittest
import io
from unittest.mock import patch, MagicMock
from django.test import TestCase
from django.contrib.auth.models import User
from reportlab.pdfgen import canvas
from docx import Document
from resume_generator.services.export_service import ExportService
from resume_generator.models import Resume, Template


class ExportServiceTestCase(TestCase):
    """Test case for ExportService."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.user = User.objects.create_user(
            username='testuser',
            password='testpass123'
        )
        self.template = Template.objects.create(
            name='Professional',
            description='A professional resume template',
            file_path='templates/professional.html'
        )
        self.resume = Resume.objects.create(
            user=self.user,
            title='Test Resume',
            content='Test content',
            template=self.template
        )
        self.export_service = ExportService()
    
    def test_init(self):
        """Test ExportService initialization."""
        self.assertIsNotNone(self.export_service)
    
    def test_generate_pdf(self):
        """Test PDF generation."""
        # Generate PDF
        pdf_content = self.export_service.generate_pdf(self.resume)
        
        # Verify PDF content
        self.assertIsNotNone(pdf_content)
        self.assertIsInstance(pdf_content, bytes)
        
        # Verify PDF header
        self.assertTrue(pdf_content.startswith(b'%PDF'))
    
    def test_generate_pdf_with_custom_content(self):
        """Test PDF generation with custom content."""
        custom_content = "Custom resume content"
        
        # Generate PDF
        pdf_content = self.export_service.generate_pdf(self.resume, custom_content)
        
        # Verify PDF content
        self.assertIsNotNone(pdf_content)
        self.assertIsInstance(pdf_content, bytes)
    
    def test_generate_pdf_empty_content(self):
        """Test PDF generation with empty content."""
        # Create resume with empty content
        empty_resume = Resume.objects.create(
            user=self.user,
            title='Empty Resume',
            content='',
            template=self.template
        )
        
        # Generate PDF
        pdf_content = self.export_service.generate_pdf(empty_resume)
        
        # Verify PDF content
        self.assertIsNotNone(pdf_content)
        self.assertIsInstance(pdf_content, bytes)
    
    def test_generate_word(self):
        """Test Word document generation."""
        # Generate Word document
        doc_content = self.export_service.generate_word(self.resume)
        
        # Verify Word document content
        self.assertIsNotNone(doc_content)
        self.assertIsInstance(doc_content, bytes)
    
    def test_generate_word_with_custom_content(self):
        """Test Word document generation with custom content."""
        custom_content = "Custom resume content"
        
        # Generate Word document
        doc_content = self.export_service.generate_word(self.resume, custom_content)
        
        # Verify Word document content
        self.assertIsNotNone(doc_content)
        self.assertIsInstance(doc_content, bytes)
    
    def test_generate_word_empty_content(self):
        """Test Word document generation with empty content."""
        # Create resume with empty content
        empty_resume = Resume.objects.create(
            user=self.user,
            title='Empty Resume',
            content='',
            template=self.template
        )
        
        # Generate Word document
        doc_content = self.export_service.generate_word(empty_resume)
        
        # Verify Word document content
        self.assertIsNotNone(doc_content)
        self.assertIsInstance(doc_content, bytes)
    
    def test_create_pdf_buffer(self):
        """Test creating PDF buffer."""
        # Create PDF buffer
        buffer = self.export_service._create_pdf_buffer("Test content")
        
        # Verify buffer
        self.assertIsNotNone(buffer)
        self.assertIsInstance(buffer, io.BytesIO)
    
    def test_create_word_document(self):
        """Test creating Word document."""
        # Create Word document
        doc = self.export_service._create_word_document("Test content")
        
        # Verify document
        self.assertIsNotNone(doc)
        self.assertIsInstance(doc, Document)
    
    def test_format_content_for_pdf(self):
        """Test formatting content for PDF."""
        # Test with basic content
        formatted = self.export_service._format_content_for_pdf("Test content")
        self.assertIsInstance(formatted, str)
        
        # Test with HTML content
        html_content = "<h1>Title</h1><p>Paragraph</p>"
        formatted = self.export_service._format_content_for_pdf(html_content)
        self.assertIsInstance(formatted, str)
        self.assertNotIn('<h1>', formatted)  # HTML tags should be removed
    
    def test_format_content_for_word(self):
        """Test formatting content for Word."""
        # Test with basic content
        formatted = self.export_service._format_content_for_word("Test content")
        self.assertIsInstance(formatted, str)
        
        # Test with HTML content
        html_content = "<h1>Title</h1><p>Paragraph</p>"
        formatted = self.export_service._format_content_for_word(html_content)
        self.assertIsInstance(formatted, str)
        # Word documents can handle some HTML formatting
    
    def test_add_pdf_metadata(self):
        """Test adding metadata to PDF."""
        # Create PDF buffer
        buffer = io.BytesIO()
        p = canvas.Canvas(buffer)
        p.drawString(100, 750, "Test")
        p.save()
        
        # Add metadata
        buffer_with_metadata = self.export_service._add_pdf_metadata(buffer, self.resume)
        
        # Verify metadata was added
        self.assertIsNotNone(buffer_with_metadata)
        self.assertIsInstance(buffer_with_metadata, io.BytesIO)
    
    def test_add_word_metadata(self):
        """Test adding metadata to Word document."""
        # Create Word document
        doc = Document()
        doc.add_paragraph("Test")
        
        # Add metadata
        doc_with_metadata = self.export_service._add_word_metadata(doc, self.resume)
        
        # Verify metadata was added
        self.assertIsNotNone(doc_with_metadata)
        self.assertIsInstance(doc_with_metadata, Document)
    
    def test_get_download_filename(self):
        """Test generating download filename."""
        # Test PDF filename
        pdf_filename = self.export_service._get_download_filename(self.resume, 'pdf')
        self.assertIn(self.resume.title, pdf_filename)
        self.assertIn('.pdf', pdf_filename)
        
        # Test Word filename
        word_filename = self.export_service._get_download_filename(self.resume, 'docx')
        self.assertIn(self.resume.title, word_filename)
        self.assertIn('.docx', word_filename)
    
    def test_get_download_filename_sanitized(self):
        """Test filename sanitization."""
        # Create resume with special characters in title
        special_resume = Resume.objects.create(
            user=self.user,
            title='Resume with/special\\chars:*?"<>|',
            content='Test content',
            template=self.template
        )
        
        # Test filename generation
        filename = self.export_service._get_download_filename(special_resume, 'pdf')
        
        # Verify special characters are removed
        self.assertNotIn('/', filename)
        self.assertNotIn('\\', filename)
        self.assertNotIn(':', filename)
        self.assertNotIn('*', filename)
        self.assertNotIn('?', filename)
        self.assertNotIn('"', filename)
        self.assertNotIn('<', filename)
        self.assertNotIn('>', filename)
        self.assertNotIn('|', filename)
    
    def test_validate_export_format(self):
        """Test export format validation."""
        # Test valid formats
        self.assertTrue(self.export_service._validate_export_format('pdf'))
        self.assertTrue(self.export_service._validate_export_format('docx'))
        
        # Test invalid formats
        self.assertFalse(self.export_service._validate_export_format('txt'))
        self.assertFalse(self.export_service._validate_export_format('html'))
        self.assertFalse(self.export_service._validate_export_format(''))
    
    def test_export_with_invalid_format(self):
        """Test export with invalid format."""
        with self.assertRaises(ValueError):
            self.export_service.export(self.resume, 'invalid_format')
    
    def test_export_method(self):
        """Test the main export method."""
        # Test PDF export
        pdf_content = self.export_service.export(self.resume, 'pdf')
        self.assertIsInstance(pdf_content, bytes)
        
        # Test Word export
        doc_content = self.export_service.export(self.resume, 'docx')
        self.assertIsInstance(doc_content, bytes)


if __name__ == '__main__':
    unittest.main()