"""
Performance tests for page load times.
These tests ensure all pages load within the 2-second threshold.
"""

import time
from django.test import TestCase, Client
from django.urls import reverse
from django.contrib.auth.models import User
from resume_generator.models import Resume, Template


class LoadTimeTestCase(TestCase):
    """Test case for page load time requirements."""
    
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
        self.resume = Resume.objects.create(
            user=self.user,
            title='Test Resume',
            content='Test content',
            template=self.template
        )
    
    def test_homepage_load_time(self):
        """Test that homepage loads in under 2 seconds."""
        start_time = time.time()
        response = self.client.get(reverse('home'))
        load_time = time.time() - start_time
        
        self.assertEqual(response.status_code, 200)
        self.assertLess(load_time, 2.0, f"Homepage took {load_time:.3f}s to load")
    
    def test_login_page_load_time(self):
        """Test that login page loads in under 2 seconds."""
        start_time = time.time()
        response = self.client.get(reverse('login'))
        load_time = time.time() - start_time
        
        self.assertEqual(response.status_code, 200)
        self.assertLess(load_time, 2.0, f"Login page took {load_time:.3f}s to load")
    
    def test_register_page_load_time(self):
        """Test that register page loads in under 2 seconds."""
        start_time = time.time()
        response = self.client.get(reverse('register'))
        load_time = time.time() - start_time
        
        self.assertEqual(response.status_code, 200)
        self.assertLess(load_time, 2.0, f"Register page took {load_time:.3f}s to load")
    
    def test_resume_list_load_time(self):
        """Test that resume list loads in under 2 seconds."""
        # Create multiple resumes to test with more data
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
        self.assertLess(load_time, 2.0, f"Resume list took {load_time:.3f}s to load")
    
    def test_resume_create_load_time(self):
        """Test that resume creation page loads in under 2 seconds."""
        self.client.login(username='testuser', password='testpass123')
        
        start_time = time.time()
        response = self.client.get(reverse('resume_create'))
        load_time = time.time() - start_time
        
        self.assertEqual(response.status_code, 200)
        self.assertLess(load_time, 2.0, f"Resume creation page took {load_time:.3f}s to load")
    
    def test_resume_edit_load_time(self):
        """Test that resume edit page loads in under 2 seconds."""
        self.client.login(username='testuser', password='testpass123')
        
        start_time = time.time()
        response = self.client.get(reverse('resume_edit', args=[self.resume.id]))
        load_time = time.time() - start_time
        
        self.assertEqual(response.status_code, 200)
        self.assertLess(load_time, 2.0, f"Resume edit page took {load_time:.3f}s to load")
    
    def test_resume_preview_load_time(self):
        """Test that resume preview page loads in under 2 seconds."""
        self.client.login(username='testuser', password='testpass123')
        
        start_time = time.time()
        response = self.client.get(reverse('resume_preview', args=[self.resume.id]))
        load_time = time.time() - start_time
        
        self.assertEqual(response.status_code, 200)
        self.assertLess(load_time, 2.0, f"Resume preview page took {load_time:.3f}s to load")
    
    def test_template_list_load_time(self):
        """Test that template list loads in under 2 seconds."""
        # Create multiple templates to test with more data
        for i in range(10):
            Template.objects.create(
                name=f'Template {i}',
                description=f'Description for template {i}',
                file_path=f'templates/template_{i}.html'
            )
        
        self.client.login(username='testuser', password='testpass123')
        
        start_time = time.time()
        response = self.client.get(reverse('template_list'))
        load_time = time.time() - start_time
        
        self.assertEqual(response.status_code, 200)
        self.assertLess(load_time, 2.0, f"Template list took {load_time:.3f}s to load")
    
    def test_chat_interface_load_time(self):
        """Test that chat interface loads in under 2 seconds."""
        self.client.login(username='testuser', password='testpass123')
        
        start_time = time.time()
        response = self.client.get(reverse('chat'))
        load_time = time.time() - start_time
        
        self.assertEqual(response.status_code, 200)
        self.assertLess(load_time, 2.0, f"Chat interface took {load_time:.3f}s to load")
    
    def test_suggestions_page_load_time(self):
        """Test that suggestions page loads in under 2 seconds."""
        self.client.login(username='testuser', password='testpass123')
        
        start_time = time.time()
        response = self.client.get(reverse('suggestions', args=[self.resume.id]))
        load_time = time.time() - start_time
        
        self.assertEqual(response.status_code, 200)
        self.assertLess(load_time, 2.0, f"Suggestions page took {load_time:.3f}s to load")
    
    def test_export_page_load_time(self):
        """Test that export page loads in under 2 seconds."""
        self.client.login(username='testuser', password='testpass123')
        
        start_time = time.time()
        response = self.client.get(reverse('export', args=[self.resume.id]))
        load_time = time.time() - start_time
        
        self.assertEqual(response.status_code, 200)
        self.assertLess(load_time, 2.0, f"Export page took {load_time:.3f}s to load")
    
    def test_api_resume_list_load_time(self):
        """Test that API resume list loads in under 2 seconds."""
        # Create multiple resumes to test with more data
        for i in range(20):
            Resume.objects.create(
                user=self.user,
                title=f'Test Resume {i}',
                content=f'Content for resume {i}',
                template=self.template
            )
        
        self.client.login(username='testuser', password='testpass123')
        
        start_time = time.time()
        response = self.client.get('/api/v1/resumes/')
        load_time = time.time() - start_time
        
        self.assertEqual(response.status_code, 200)
        self.assertLess(load_time, 2.0, f"API resume list took {load_time:.3f}s to load")
    
    def test_api_template_list_load_time(self):
        """Test that API template list loads in under 2 seconds."""
        # Create multiple templates to test with more data
        for i in range(20):
            Template.objects.create(
                name=f'Template {i}',
                description=f'Description for template {i}',
                file_path=f'templates/template_{i}.html'
            )
        
        self.client.login(username='testuser', password='testpass123')
        
        start_time = time.time()
        response = self.client.get('/api/v1/templates/')
        load_time = time.time() - start_time
        
        self.assertEqual(response.status_code, 200)
        self.assertLess(load_time, 2.0, f"API template list took {load_time:.3f}s to load")
    
    def test_concurrent_requests_load_time(self):
        """Test that the application handles concurrent requests within time limits."""
        import threading
        import queue
        
        # Create a queue to store results
        results = queue.Queue()
        
        def make_request():
            """Make a request and record the load time."""
            start_time = time.time()
            response = self.client.get(reverse('home'))
            load_time = time.time() - start_time
            results.put((response.status_code, load_time))
        
        # Create 10 concurrent threads
        threads = []
        for _ in range(10):
            thread = threading.Thread(target=make_request)
            threads.append(thread)
            thread.start()
        
        # Wait for all threads to complete
        for thread in threads:
            thread.join()
        
        # Check results
        while not results.empty():
            status_code, load_time = results.get()
            self.assertEqual(status_code, 200)
            self.assertLess(load_time, 2.0, f"Concurrent request took {load_time:.3f}s to load")
    
    def test_large_resume_content_load_time(self):
        """Test that pages load quickly even with large resume content."""
        # Create a resume with large content
        large_content = "This is a large resume content. " * 1000  # Approximately 20KB of text
        large_resume = Resume.objects.create(
            user=self.user,
            title='Large Resume',
            content=large_content,
            template=self.template
        )
        
        self.client.login(username='testuser', password='testpass123')
        
        # Test preview page with large content
        start_time = time.time()
        response = self.client.get(reverse('resume_preview', args=[large_resume.id]))
        load_time = time.time() - start_time
        
        self.assertEqual(response.status_code, 200)
        self.assertLess(load_time, 2.0, f"Large resume preview took {load_time:.3f}s to load")
        
        # Test edit page with large content
        start_time = time.time()
        response = self.client.get(reverse('resume_edit', args=[large_resume.id]))
        load_time = time.time() - start_time
        
        self.assertEqual(response.status_code, 200)
        self.assertLess(load_time, 2.0, f"Large resume edit took {load_time:.3f}s to load")
    
    def test_database_query_optimization(self):
        """Test that database queries are optimized."""
        from django.test.utils import override_settings
        from django.conf import settings
        
        # Enable debug to capture queries
        with override_settings(DEBUG=True):
            # Reset query count
            from django.db import connection
            connection.queries_log.clear()
            
            # Make a request
            self.client.login(username='testuser', password='testpass123')
            response = self.client.get(reverse('resume_list'))
            
            # Check query count
            query_count = len(connection.queries)
            self.assertLess(query_count, 10, f"Resume list made {query_count} database queries")
            
            # Check response time
            self.assertEqual(response.status_code, 200)