# API Documentation

This document provides information about the REST API endpoints available in the AI-Powered Resume Generator application.

## Base URL

All API endpoints are relative to the base URL:
```
http://localhost:8000/api/v1/
```

## Authentication

Most API endpoints require authentication. Include your session cookie or API token in your requests.

## Endpoints

### Authentication

#### Login
```
POST /api/v1/auth/login/
```

Request Body:
```json
{
  "username": "your_username",
  "password": "your_password"
}
```

Response:
```json
{
  "success": true,
  "user": {
    "id": 1,
    "username": "your_username",
    "email": "user@example.com"
  }
}
```

#### Logout
```
POST /api/v1/auth/logout/
```

Response:
```json
{
  "success": true
}
```

#### Register
```
POST /api/v1/auth/register/
```

Request Body:
```json
{
  "username": "new_user",
  "email": "user@example.com",
  "password": "secure_password"
}
```

Response:
```json
{
  "success": true,
  "user": {
    "id": 2,
    "username": "new_user",
    "email": "user@example.com"
  }
}
```

### Resumes

#### List Resumes
```
GET /api/v1/resumes/
```

Response:
```json
{
  "count": 2,
  "results": [
    {
      "id": 1,
      "title": "Software Engineer Resume",
      "created_at": "2023-01-01T12:00:00Z",
      "updated_at": "2023-01-02T15:30:00Z",
      "template": {
        "id": 1,
        "name": "Professional"
      }
    },
    {
      "id": 2,
      "title": "Product Manager Resume",
      "created_at": "2023-01-03T09:15:00Z",
      "updated_at": "2023-01-03T09:15:00Z",
      "template": {
        "id": 2,
        "name": "Modern"
      }
    }
  ]
}
```

#### Get Resume Details
```
GET /api/v1/resumes/{id}/
```

Response:
```json
{
  "id": 1,
  "title": "Software Engineer Resume",
  "personal_info": {
    "full_name": "John Doe",
    "email": "john@example.com",
    "phone": "+1234567890",
    "location": "San Francisco, CA"
  },
  "summary": "Experienced software engineer...",
  "experience": [
    {
      "company": "Tech Company",
      "position": "Senior Software Engineer",
      "start_date": "2020-01-01",
      "end_date": "2023-01-01",
      "description": "Led development of..."
    }
  ],
  "education": [
    {
      "institution": "University of Technology",
      "degree": "Bachelor of Science in Computer Science",
      "start_date": "2015-09-01",
      "end_date": "2019-05-01"
    }
  ],
  "skills": ["Python", "JavaScript", "Django", "React"],
  "template": {
    "id": 1,
    "name": "Professional",
    "description": "A clean, professional template"
  },
  "created_at": "2023-01-01T12:00:00Z",
  "updated_at": "2023-01-02T15:30:00Z"
}
```

#### Create Resume
```
POST /api/v1/resumes/
```

Request Body:
```json
{
  "title": "New Resume",
  "personal_info": {
    "full_name": "Jane Smith",
    "email": "jane@example.com",
    "phone": "+1234567890",
    "location": "New York, NY"
  },
  "summary": "A brief professional summary...",
  "experience": [],
  "education": [],
  "skills": [],
  "template_id": 1
}
```

Response:
```json
{
  "id": 3,
  "title": "New Resume",
  "created_at": "2023-01-04T10:00:00Z",
  "updated_at": "2023-01-04T10:00:00Z"
}
```

#### Update Resume
```
PUT /api/v1/resumes/{id}/
```

Request Body:
```json
{
  "title": "Updated Resume Title",
  "summary": "Updated summary..."
}
```

Response:
```json
{
  "id": 1,
  "title": "Updated Resume Title",
  "updated_at": "2023-01-04T11:00:00Z"
}
```

#### Delete Resume
```
DELETE /api/v1/resumes/{id}/
```

Response:
```json
{
  "success": true
}
```

### Chat

#### Start Conversation
```
POST /api/v1/chat/start/
```

Request Body:
```json
{
  "resume_id": 1
}
```

Response:
```json
{
  "conversation_id": "conv_123456",
  "message": "Hello! I'm here to help you create your resume. Let's start with your personal information. What is your full name?"
}
```

#### Send Message
```
POST /api/v1/chat/message/
```

Request Body:
```json
{
  "conversation_id": "conv_123456",
  "message": "John Doe"
}
```

Response:
```json
{
  "message": "Thank you, John. What is your email address?",
  "suggestions": ["john@example.com", "john.doe@company.com"]
}
```

#### Get Conversation History
```
GET /api/v1/chat/{conversation_id}/history/
```

Response:
```json
{
  "conversation_id": "conv_123456",
  "messages": [
    {
      "sender": "bot",
      "message": "Hello! I'm here to help you create your resume...",
      "timestamp": "2023-01-04T10:00:00Z"
    },
    {
      "sender": "user",
      "message": "John Doe",
      "timestamp": "2023-01-04T10:01:00Z"
    },
    {
      "sender": "bot",
      "message": "Thank you, John. What is your email address?",
      "timestamp": "2023-01-04T10:01:30Z"
    }
  ]
}
```

### AI Suggestions

#### Get Suggestions
```
POST /api/v1/ai/suggestions/
```

Request Body:
```json
{
  "resume_id": 1,
  "section": "summary",
  "content": "I am a software engineer with experience."
}
```

Response:
```json
{
  "suggestions": [
    {
      "id": "sug_123",
      "type": "improvement",
      "original": "I am a software engineer with experience.",
      "suggested": "Experienced software engineer with 5+ years of expertise in full-stack development.",
      "confidence": 0.85,
      "reason": "More specific and impactful language"
    }
  ]
}
```

#### Apply Suggestion
```
POST /api/v1/ai/suggestions/{suggestion_id}/apply/
```

Response:
```json
{
  "success": true,
  "updated_content": "Experienced software engineer with 5+ years of expertise in full-stack development."
}
```

### Templates

#### List Templates
```
GET /api/v1/templates/
```

Response:
```json
{
  "count": 3,
  "results": [
    {
      "id": 1,
      "name": "Professional",
      "description": "A clean, professional template suitable for most industries",
      "thumbnail": "/static/images/template-thumbnails/professional.png"
    },
    {
      "id": 2,
      "name": "Modern",
      "description": "A contemporary template with a modern design",
      "thumbnail": "/static/images/template-thumbnails/modern.png"
    },
    {
      "id": 3,
      "name": "Creative",
      "description": "A creative template for design and artistic roles",
      "thumbnail": "/static/images/template-thumbnails/creative.png"
    }
  ]
}
```

#### Apply Template
```
POST /api/v1/resumes/{id}/apply_template/
```

Request Body:
```json
{
  "template_id": 2
}
```

Response:
```json
{
  "success": true,
  "template": {
    "id": 2,
    "name": "Modern"
  }
}
```

### Export

#### Export Resume
```
POST /api/v1/resumes/{id}/export/
```

Request Body:
```json
{
  "format": "pdf"
}
```

Response:
```json
{
  "download_url": "/api/v1/downloads/exp_123456/",
  "expires_at": "2023-01-04T12:00:00Z"
}
```

#### Download Exported File
```
GET /api/v1/downloads/{download_id}/
```

Response: Binary file content

## Error Responses

All endpoints may return error responses:

```json
{
  "error": {
    "code": "VALIDATION_ERROR",
    "message": "Invalid input data",
    "details": {
      "field": "email",
      "reason": "This field is required"
    }
  }
}
```

Common error codes:
- `AUTHENTICATION_REQUIRED`: Authentication is required
- `PERMISSION_DENIED`: You don't have permission to access this resource
- `VALIDATION_ERROR`: Invalid input data
- `NOT_FOUND`: Resource not found
- `RATE_LIMIT_EXCEEDED`: Too many requests
- `INTERNAL_ERROR`: Server error

## Rate Limiting

API requests are limited to:
- 100 requests per minute per authenticated user
- 10 requests per minute for unauthenticated users

## Versioning

The current API version is v1. Future versions will be available at `/api/v2/`, `/api/v3/`, etc.