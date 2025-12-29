"""
Performance tests for the Resume Generator application.
These tests ensure the application meets the 2-second response time requirement.
"""

import time
from django.test import TestCase, Client
from django.urls import reverse
from django.contrib.auth.models import User
from resume_generator.models import Resume, Template


class PerformanceTestCase(TestCase):
    """Test case for performance requirements."""
    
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
    
    def test_homepage_load_time(self):
        """Test that homepage loads in under 2 seconds."""
        start_time = time.time()
        response = self.client.get(reverse('home'))
        load_time = time.time() - start_time
        
        self.assertEqual(response.status_code, 200)
        self.assertLess(load_time, 2.0, f"Homepage took {load_time:.2f}s to load")
    
    def test_resume_list_load_time(self):
        """Test that resume list loads in under 2 seconds."""
        # Create some test resumes
        for i in range(10):
            Resume.objects.create(
                user=self.user,
                title=f'Test Resume {i}',
                content=f'Content for resume {i}',
                template=self.template
            )
        
        self.client.login(username='testuser', password='testpass123')
        
        start_time = time.time()
        response = self.client.get(reverse('resume_list'))
        load_time = time.time() - start_time
        
        self.assertEqual(response.status_code, 200)
        self.assertLess(load_time, 2.0, f"Resume list took {load_time:.2f}s to load")
    
    def test_resume_creation_load_time(self):
        """Test that resume creation page loads in under 2 seconds."""
        self.client.login(username='testuser', password='testpass123')
        
        start_time = time.time()
        response = self.client.get(reverse('resume_create'))
        load_time = time.time() - start_time
        
        self.assertEqual(response.status_code, 200)
        self.assertLess(load_time, 2.0, f"Resume creation page took {load_time:.2f}s to load")
    
    def test_chat_interface_load_time(self):
        """Test that chat interface loads in under 2 seconds."""
        self.client.login(username='testuser', password='testpass123')
        
        start_time = time.time()
        response = self.client.get(reverse('chat'))
        load_time = time.time() - start_time
        
        self.assertEqual(response.status_code, 200)
        self.assertLess(load_time, 2.0, f"Chat interface took {load_time:.2f}s to load")
    
    def test_template_list_load_time(self):
        """Test that template list loads in under 2 seconds."""
        self.client.login(username='testuser', password='testpass123')
        
        start_time = time.time()
        response = self.client.get(reverse('template_list'))
        load_time = time.time() - start_time
        
        self.assertEqual(response.status_code, 200)
        self.assertLess(load_time, 2.0, f"Template list took {load_time:.2f}s to load")