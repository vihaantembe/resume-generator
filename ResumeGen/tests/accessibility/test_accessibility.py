"""
Accessibility tests for the Resume Generator application.
These tests ensure the application meets accessibility standards.
"""

from django.test import TestCase, Client
from django.urls import reverse
from django.contrib.auth.models import User
from resume_generator.models import Resume, Template


class AccessibilityTestCase(TestCase):
    """Test case for accessibility requirements."""
    
    def setUp(self):
        """Set up test data."""
        self.client = Client()
        self.user = User.objects.create_user(
            username='testuser',
            password='testpass123'
        )
        self.template = Template.objects.create(
            name='Professional',
            description='A professional resume template',
            file_path='templates/professional.html'
        )
    
    def test_homepage_has_proper_heading_structure(self):
        """Test that homepage has proper heading structure."""
        response = self.client.get(reverse('home'))
        self.assertEqual(response.status_code, 200)
        
        # Check for h1 tag
        self.assertContains(response, '<h1')
        
        # Check for alt text on images
        self.assertContains(response, 'alt=')
    
    def test_resume_list_has_proper_table_headers(self):
        """Test that resume list has proper table headers for screen readers."""
        # Create test resumes
        for i in range(3):
            Resume.objects.create(
                user=self.user,
                title=f'Test Resume {i}',
                content=f'Content for resume {i}',
                template=self.template
            )
        
        self.client.login(username='testuser', password='testpass123')
        response = self.client.get(reverse('resume_list'))
        self.assertEqual(response.status_code, 200)
        
        # Check for table headers
        self.assertContains(response, '<th')
    
    def test_forms_have_proper_labels(self):
        """Test that forms have proper labels for accessibility."""
        self.client.login(username='testuser', password='testpass123')
        response = self.client.get(reverse('resume_create'))
        self.assertEqual(response.status_code, 200)
        
        # Check for label tags
        self.assertContains(response, '<label')
        
        # Check for form inputs with proper attributes
        self.assertContains(response, 'id=')
        self.assertContains(response, 'name=')
    
    def test_navigation_has_aria_labels(self):
        """Test that navigation elements have proper ARIA labels."""
        response = self.client.get(reverse('home'))
        self.assertEqual(response.status_code, 200)
        
        # Check for navigation landmarks
        self.assertContains(response, '<nav')
        
        # Check for ARIA attributes
        self.assertContains(response, 'aria-')
    
    def test_color_contrast_requirements(self):
        """Test that color contrast meets accessibility requirements."""
        # This is a basic check - in a real implementation, you would use
        # a tool like axe-core or pa11y to check color contrast
        response = self.client.get(reverse('home'))
        self.assertEqual(response.status_code, 200)
        
        # Check for CSS that might indicate good contrast practices
        # This is a simplified check - real contrast checking requires visual analysis
        self.assertContains(response, 'css')
    
    def test_keyboard_navigation_support(self):
        """Test that the application supports keyboard navigation."""
        response = self.client.get(reverse('home'))
        self.assertEqual(response.status_code, 200)
        
        # Check for tabindex attributes
        self.assertContains(response, 'tabindex')
        
        # Check for focus indicators
        self.assertContains(response, 'focus')
    
    def test_error_messages_are_accessible(self):
        """Test that error messages are accessible to screen readers."""
        self.client.login(username='testuser', password='testpass123')
        
        # Submit an empty form to trigger validation errors
        response = self.client.post(reverse('resume_create'), {})
        
        # Check for error messages
        self.assertContains(response, 'error')
        
        # Check for ARIA live regions
        self.assertContains(response, 'aria-live')
    
    def test_chat_interface_accessibility(self):
        """Test that chat interface is accessible."""
        self.client.login(username='testuser', password='testpass123')
        response = self.client.get(reverse('chat'))
        self.assertEqual(response.status_code, 200)
        
        # Check for proper ARIA roles
        self.assertContains(response, 'role=')
        
        # Check for announcements
        self.assertContains(response, 'aria-atomic')