"""
Unit tests for the Template service.
"""

import unittest
from unittest.mock import patch, MagicMock
from django.test import TestCase
from django.contrib.auth.models import User
from resume_generator.services.template_service import TemplateService
from resume_generator.models import Resume, Template


class TemplateServiceTestCase(TestCase):
    """Test case for TemplateService."""
    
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
        self.template_service = TemplateService()
    
    def test_init(self):
        """Test TemplateService initialization."""
        self.assertIsNotNone(self.template_service)
    
    def test_get_all_templates(self):
        """Test getting all templates."""
        # Create additional templates
        Template.objects.create(
            name='Modern',
            description='A modern resume template',
            file_path='templates/modern.html'
        )
        Template.objects.create(
            name='Creative',
            description='A creative resume template',
            file_path='templates/creative.html'
        )
        
        # Get all templates
        templates = self.template_service.get_all_templates()
        
        # Verify result
        self.assertEqual(len(templates), 3)
        self.assertIn(self.template, templates)
    
    def test_get_template_by_id(self):
        """Test getting a template by ID."""
        # Get template by ID
        template = self.template_service.get_template_by_id(self.template.id)
        
        # Verify result
        self.assertEqual(template, self.template)
    
    def test_get_template_by_id_invalid(self):
        """Test getting a template with invalid ID."""
        with self.assertRaises(Template.DoesNotExist):
            self.template_service.get_template_by_id(999)
    
    def test_apply_template(self):
        """Test applying a template to a resume."""
        # Apply template
        rendered_resume = self.template_service.apply_template(self.resume, self.template.id)
        
        # Verify result
        self.assertIsInstance(rendered_resume, str)
        self.assertIn('Test content', rendered_resume)
    
    def test_apply_template_invalid_template(self):
        """Test applying an invalid template."""
        with self.assertRaises(Template.DoesNotExist):
            self.template_service.apply_template(self.resume, 999)
    
    def test_preview_template(self):
        """Test previewing a template with sample data."""
        # Preview template
        preview = self.template_service.preview_template(self.template.id)
        
        # Verify result
        self.assertIsInstance(preview, str)
        self.assertIn('Sample', preview)  # Sample data should be included
    
    def test_get_template_thumbnail(self):
        """Test getting template thumbnail path."""
        # Get thumbnail
        thumbnail = self.template_service.get_template_thumbnail(self.template.id)
        
        # Verify result
        self.assertIsInstance(thumbnail, str)
        self.assertIn('template-thumbnails', thumbnail)
    
    def test_get_template_thumbnail_missing(self):
        """Test getting thumbnail for template without thumbnail."""
        # Create template without thumbnail
        no_thumb_template = Template.objects.create(
            name='No Thumbnail',
            description='Template without thumbnail',
            file_path='templates/no_thumb.html'
        )
        
        # Get thumbnail
        thumbnail = self.template_service.get_template_thumbnail(no_thumb_template.id)
        
        # Verify default thumbnail is returned
        self.assertIn('template-placeholder', thumbnail)
    
    def test_validate_template(self):
        """Test template validation."""
        # Test valid template
        is_valid = self.template_service.validate_template(self.template)
        self.assertTrue(is_valid)
        
        # Test template with missing file
        invalid_template = Template.objects.create(
            name='Invalid',
            description='Invalid template',
            file_path='templates/missing.html'
        )
        is_valid = self.template_service.validate_template(invalid_template)
        self.assertFalse(is_valid)
    
    def test_get_template_variables(self):
        """Test extracting variables from template."""
        # Create template with variables
        var_template = Template.objects.create(
            name='Variable Template',
            description='Template with variables',
            file_path='templates/variable.html'
        )
        
        # Mock template file content
        with patch('builtins.open', unittest.mock.mock_open(read_data='<html>{{ name }}</html>')):
            variables = self.template_service.get_template_variables(var_template.id)
            
            # Verify variables
            self.assertIn('name', variables)
    
    def test_render_template_with_data(self):
        """Test rendering template with custom data."""
        # Custom data
        data = {
            'name': 'John Doe',
            'email': 'john@example.com',
            'phone': '123-456-7890'
        }
        
        # Render template
        rendered = self.template_service._render_template_with_data(self.template, data)
        
        # Verify result
        self.assertIsInstance(rendered, str)
    
    def test_get_template_css(self):
        """Test getting template CSS."""
        # Get CSS
        css = self.template_service.get_template_css(self.template.id)
        
        # Verify result
        self.assertIsInstance(css, str)
    
    def test_get_template_css_missing(self):
        """Test getting CSS for template without CSS file."""
        # Create template without CSS
        no_css_template = Template.objects.create(
            name='No CSS',
            description='Template without CSS',
            file_path='templates/no_css.html'
        )
        
        # Get CSS
        css = self.template_service.get_template_css(no_css_template.id)
        
        # Verify empty CSS is returned
        self.assertEqual(css, '')
    
    def test_create_template(self):
        """Test creating a new template."""
        # Template data
        template_data = {
            'name': 'New Template',
            'description': 'A new template',
            'file_path': 'templates/new.html'
        }
        
        # Create template
        new_template = self.template_service.create_template(template_data)
        
        # Verify template was created
        self.assertEqual(new_template.name, 'New Template')
        self.assertEqual(new_template.description, 'A new template')
        self.assertEqual(new_template.file_path, 'templates/new.html')
    
    def test_update_template(self):
        """Test updating an existing template."""
        # Update data
        update_data = {
            'name': 'Updated Template',
            'description': 'Updated description'
        }
        
        # Update template
        updated_template = self.template_service.update_template(self.template.id, update_data)
        
        # Verify template was updated
        self.assertEqual(updated_template.name, 'Updated Template')
        self.assertEqual(updated_template.description, 'Updated description')
        # File path should remain unchanged
        self.assertEqual(updated_template.file_path, self.template.file_path)
    
    def test_delete_template(self):
        """Test deleting a template."""
        # Delete template
        result = self.template_service.delete_template(self.template.id)
        
        # Verify template was deleted
        self.assertTrue(result)
        with self.assertRaises(Template.DoesNotExist):
            Template.objects.get(id=self.template.id)
    
    def test_delete_template_invalid(self):
        """Test deleting a template with invalid ID."""
        with self.assertRaises(Template.DoesNotExist):
            self.template_service.delete_template(999)
    
    def test_duplicate_template(self):
        """Test duplicating a template."""
        # Duplicate template
        duplicated_template = self.template_service.duplicate_template(
            self.template.id, 
            'Duplicated Template'
        )
        
        # Verify template was duplicated
        self.assertEqual(duplicated_template.name, 'Duplicated Template')
        self.assertEqual(duplicated_template.description, self.template.description)
        self.assertEqual(duplicated_template.file_path, self.template.file_path)
        # IDs should be different
        self.assertNotEqual(duplicated_template.id, self.template.id)
    
    def test_get_template_usage_count(self):
        """Test getting template usage count."""
        # Create additional resumes with the same template
        Resume.objects.create(
            user=self.user,
            title='Resume 2',
            content='Content 2',
            template=self.template
        )
        Resume.objects.create(
            user=self.user,
            title='Resume 3',
            content='Content 3',
            template=self.template
        )
        
        # Get usage count
        count = self.template_service.get_template_usage_count(self.template.id)
        
        # Verify count
        self.assertEqual(count, 3)  # Original resume + 2 new ones
    
    def test_get_popular_templates(self):
        """Test getting popular templates."""
        # Create additional templates and resumes
        popular_template = Template.objects.create(
            name='Popular',
            description='A popular template',
            file_path='templates/popular.html'
        )
        
        # Create multiple resumes with popular template
        for i in range(5):
            Resume.objects.create(
                user=self.user,
                title=f'Popular Resume {i}',
                content=f'Content {i}',
                template=popular_template
            )
        
        # Get popular templates
        popular_templates = self.template_service.get_popular_templates(limit=2)
        
        # Verify result
        self.assertLessEqual(len(popular_templates), 2)
        self.assertIn(popular_template, popular_templates)


if __name__ == '__main__':
    unittest.main()