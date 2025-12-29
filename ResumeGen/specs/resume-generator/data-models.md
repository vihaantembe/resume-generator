# Data Models and API Contracts: AI-Powered Resume Generator

## Data Models

### User Model
```python
from django.contrib.auth.models import AbstractUser
from django.db import models

class User(AbstractUser):
    # Django's AbstractUser already includes: username, email, password, first_name, last_name
    # We can add additional fields if needed
    
    # Relationships are automatically created through related_name in other models
    
    def __str__(self):
        return self.username
```

### Resume Model
```python
class Resume(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='resumes')
    template = models.ForeignKey('Template', on_delete=models.CASCADE, related_name='resumes')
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
```

### Conversation Model
```python
class Conversation(models.Model):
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
```

### Template Model
```python
class Template(models.Model):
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
```

### Suggestion Model
```python
class Suggestion(models.Model):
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
```

## API Contracts

### Django URL Patterns and Views

### Chat Endpoints

#### POST /api/chat/start
Initialize a new conversation for resume creation.

**Request:**
```json
{
    "user_id": 123,
    "resume_title": "Software Developer Resume"
}
```

**Response:**
```json
{
    "success": true,
    "conversation_id": 456,
    "message": {
        "id": "msg_001",
        "type": "bot",
        "content": "Welcome! I'll help you create a professional resume. Let's start with your basic information. What's your full name?",
        "timestamp": "2025-12-27T07:30:00Z"
    },
    "current_step": "personal_info_name"
}
```

#### POST /api/chat/message
Send a message and get AI response.

**Request:**
```json
{
    "conversation_id": 456,
    "message": "John Doe",
    "user_id": 123
}
```

**Response:**
```json
{
    "success": true,
    "message": {
        "id": "msg_002",
        "type": "bot",
        "content": "Great, John! Now what's your email address and phone number?",
        "timestamp": "2025-12-27T07:30:15Z"
    },
    "current_step": "personal_info_contact",
    "resume_update": {
        "personal_info": {
            "name": "John Doe"
        }
    }
}
```

#### GET /api/chat/history/{conversation_id}
Retrieve conversation history.

**Response:**
```json
{
    "success": true,
    "conversation": {
        "id": 456,
        "messages": [
            {
                "id": "msg_001",
                "type": "bot",
                "content": "Welcome! I'll help you create...",
                "timestamp": "2025-12-27T07:30:00Z"
            },
            {
                "id": "msg_002",
                "type": "user",
                "content": "John Doe",
                "timestamp": "2025-12-27T07:30:10Z"
            }
        ],
        "current_step": "personal_info_contact",
        "is_completed": false
    }
}
```

### Resume Endpoints

#### POST /api/resume
Create a new resume.

**Request:**
```json
{
    "user_id": 123,
    "title": "Software Developer Resume",
    "template_id": 1
}
```

**Response:**
```json
{
    "success": true,
    "resume": {
        "id": 789,
        "title": "Software Developer Resume",
        "template_id": 1,
        "personal_info": {},
        "summary": "",
        "experience": [],
        "education": [],
        "skills": [],
        "projects": [],
        "created_at": "2025-12-27T07:30:00Z"
    }
}
```

#### GET /api/resume/{id}
Retrieve resume details.

**Response:**
```json
{
    "success": true,
    "resume": {
        "id": 789,
        "title": "Software Developer Resume",
        "template": {
            "id": 1,
            "name": "Professional",
            "css_styles": "...",
            "html_structure": "..."
        },
        "personal_info": {
            "name": "John Doe",
            "email": "john@example.com",
            "phone": "+1234567890"
        },
        "summary": "Experienced software developer...",
        "experience": [
            {
                "company": "Tech Corp",
                "position": "Senior Developer",
                "duration": "2020-2023",
                "description": "Led development of..."
            }
        ],
        "education": [],
        "skills": [],
        "projects": []
    }
}
```

#### PUT /api/resume/{id}
Update resume content.

**Request:**
```json
{
    "summary": "Updated summary with better description",
    "experience": [
        {
            "company": "Tech Corp",
            "position": "Senior Developer",
            "duration": "2020-2023",
            "description": "Led development of enterprise applications"
        }
    ]
}
```

**Response:**
```json
{
    "success": true,
    "resume": {
        "id": 789,
        "updated_at": "2025-12-27T07:35:00Z",
        "changes": {
            "summary": "updated",
            "experience": "updated"
        }
    }
}
```

### Template Endpoints

#### GET /api/templates
List available templates.

**Response:**
```json
{
    "success": true,
    "templates": [
        {
            "id": 1,
            "name": "Professional",
            "description": "Clean and professional template",
            "thumbnail": "/templates/professional/thumb.png",
            "is_premium": false
        },
        {
            "id": 2,
            "name": "Modern",
            "description": "Contemporary design with sidebar",
            "thumbnail": "/templates/modern/thumb.png",
            "is_premium": true
        }
    ]
}
```

#### POST /api/resume/{id}/apply-template
Apply template to resume.

**Request:**
```json
{
    "template_id": 2
}
```

**Response:**
```json
{
    "success": true,
    "resume": {
        "id": 789,
        "template_id": 2,
        "preview_url": "/api/resume/789/preview"
    }
}
```

### Suggestion Endpoints

#### POST /api/suggestions/generate
Generate AI suggestions for resume.

**Request:**
```json
{
    "resume_id": 789,
    "sections": ["summary", "experience"],
    "focus_areas": ["action_verbs", "quantification", "keywords"]
}
```

**Response:**
```json
{
    "success": true,
    "suggestions": [
        {
            "id": 1001,
            "section": "summary",
            "original_text": "Experienced software developer",
            "suggested_text": "Results-driven software developer with 5+ years of experience",
            "explanation": "Added quantifiable experience and stronger action verb",
            "confidence_score": 0.85,
            "suggestion_type": "quantification"
        }
    ],
    "generated_at": "2025-12-27T07:40:00Z"
}
```

#### PUT /api/suggestions/{id}/apply
Apply suggestion to resume.

**Response:**
```json
{
    "success": true,
    "resume": {
        "id": 789,
        "updated_section": "summary",
        "updated_at": "2025-12-27T07:41:00Z"
    },
    "suggestion": {
        "id": 1001,
        "is_applied": true
    }
}
```

### Export Endpoints

#### POST /api/export/pdf
Generate PDF export.

**Request:**
```json
{
    "resume_id": 789,
    "options": {
        "include_photo": false,
        "page_size": "A4",
        "margin": "normal"
    }
}
```

**Response:**
```json
{
    "success": true,
    "download_url": "/api/download/resume_789_20251227.pdf",
    "file_size": 125832,
    "expires_at": "2025-12-27T08:41:00Z"
}
```

#### POST /api/export/word
Generate Word export.

**Request:**
```json
{
    "resume_id": 789,
    "options": {
        "format": "docx",
        "compatibility": "modern"
    }
}
```

**Response:**
```json
{
    "success": true,
    "download_url": "/api/download/resume_789_20251227.docx",
    "file_size": 98765,
    "expires_at": "2025-12-27T08:41:00Z"
}
```

## Error Response Format

All API endpoints return consistent error responses:

```json
{
    "success": false,
    "error": {
        "code": "VALIDATION_ERROR",
        "message": "Invalid email format",
        "details": {
            "field": "email",
            "value": "invalid-email"
        }
    },
    "timestamp": "2025-12-27T07:30:00Z"
}
```

## Common Error Codes

- `VALIDATION_ERROR`: Input validation failed
- `AUTHENTICATION_ERROR`: User not authenticated
- `AUTHORIZATION_ERROR`: User not authorized for action
- `RESOURCE_NOT_FOUND`: Requested resource doesn't exist
- `RATE_LIMIT_EXCEEDED`: API rate limit exceeded
- `EXTERNAL_API_ERROR`: Error with external service (e.g., Gemini API)
- `DATABASE_ERROR`: Database operation failed
- `FILE_GENERATION_ERROR`: Error generating export files

## Data Validation Rules

### User Input
- Name: 2-100 characters, alphanumeric and spaces only
- Email: Valid email format
- Phone: Valid phone number format (international supported)
- Password: Minimum 8 characters, at least one uppercase, one lowercase, one number

### Resume Content
- Title: 5-200 characters
- Summary: Maximum 500 characters
- Experience items: Maximum 1000 characters each
- Skills: Maximum 50 characters per skill
- Projects: Maximum 1000 characters per project

### API Limits
- Chat messages: Maximum 1000 characters per message
- Conversation duration: Maximum 24 hours
- Resume exports: Maximum 10 per hour per user
- AI suggestions: Maximum 20 per resume section