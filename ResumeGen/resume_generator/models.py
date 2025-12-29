"""
Django models for resume_generator project.
"""
import uuid
from django.contrib.auth.models import AbstractUser
from django.db import models
from django.utils import timezone


class User(AbstractUser):
    """
    Custom User model extending Django's AbstractUser.
    Django's AbstractUser already includes: username, email, password, first_name, last_name
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    
    def __str__(self):
        return self.username


class Template(models.Model):
    """
    Resume template model with HTML structure and CSS styles.
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    name = models.CharField(max_length=100)
    description = models.TextField(blank=True)
    css_styles = models.TextField()  # CSS for template styling
    html_structure = models.TextField()  # HTML template structure
    thumbnail = models.CharField(max_length=200, blank=True)  # Path to thumbnail image
    is_active = models.BooleanField(default=True)
    is_premium = models.BooleanField(default=False)
    
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['name']
    
    def __str__(self):
        return self.name


class Resume(models.Model):
    """
    Resume model containing all resume sections and content.
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='resumes')
    template = models.ForeignKey(Template, on_delete=models.CASCADE, related_name='resumes')
    title = models.CharField(max_length=200)
    
    # Resume sections (stored as JSON fields)
    personal_info = models.JSONField(default=dict)
    summary = models.TextField(blank=True)
    experience = models.JSONField(default=list)
    education = models.JSONField(default=list)
    skills = models.JSONField(default=list)
    projects = models.JSONField(default=list)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['-updated_at']
    
    def __str__(self):
        return f"{self.title} - {self.user.username}"


class Conversation(models.Model):
    """
    Conversation model for tracking chatbot interactions.
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='conversations')
    resume = models.ForeignKey(Resume, on_delete=models.CASCADE, related_name='conversations')
    
    # Conversation data
    messages = models.JSONField(default=list)  # List of message objects
    context = models.JSONField(default=dict)  # Conversation context
    current_step = models.CharField(max_length=50, default='welcome')
    is_completed = models.BooleanField(default=False)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['-updated_at']
    
    def __str__(self):
        return f"Conversation for {self.resume.title}"


class Suggestion(models.Model):
    """
    AI-powered suggestions for improving resume content.
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    resume = models.ForeignKey(Resume, on_delete=models.CASCADE, related_name='suggestions')
    
    # Suggestion details
    section = models.CharField(max_length=50)  # Which section this applies to
    original_text = models.TextField()
    suggested_text = models.TextField()
    explanation = models.TextField(blank=True)  # Why this suggestion was made
    confidence_score = models.FloatField(null=True, blank=True)  # AI confidence in suggestion
    suggestion_type = models.CharField(max_length=50, blank=True)  # e.g., 'action_verb', 'quantify', 'keyword'
    
    is_applied = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['-created_at']
    
    def __str__(self):
        return f"Suggestion for {self.resume.title} - {self.section}"


class Export(models.Model):
    """
    Export model for tracking generated resume files.
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    resume = models.ForeignKey(Resume, on_delete=models.CASCADE, related_name='exports')
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='exports')
    
    # Export details
    format = models.CharField(max_length=10)  # 'pdf' or 'docx'
    file_path = models.CharField(max_length=255)
    file_size = models.IntegerField(null=True, blank=True)
    
    # Download management
    download_count = models.IntegerField(default=0)
    expires_at = models.DateTimeField()
    
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.format.upper()} export for {self.resume.title}"
    
    @property
    def is_expired(self):
        return timezone.now() > self.expires_at