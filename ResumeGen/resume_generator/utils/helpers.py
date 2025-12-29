"""
Helper utilities for resume_generator project.
"""
import os
import uuid
import json
from datetime import datetime
from typing import Dict, Any, List, Optional
from django.conf import settings
from django.utils import timezone


def generate_unique_filename(original_filename: str, prefix: str = "") -> str:
    """
    Generate a unique filename with timestamp and UUID.
    
    Args:
        original_filename: Original filename
        prefix: Optional prefix for the filename
        
    Returns:
        Unique filename string
    """
    # Extract file extension
    name, ext = os.path.splitext(original_filename)
    
    # Generate timestamp and UUID
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    unique_id = str(uuid.uuid4())[:8]
    
    # Build filename
    parts = [part for part in [prefix, timestamp, unique_id] if part]
    new_name = "_".join(parts)
    
    return f"{new_name}{ext}"


def format_file_size(size_bytes: int) -> str:
    """
    Format file size in human-readable format.
    
    Args:
        size_bytes: File size in bytes
        
    Returns:
        Formatted file size string
    """
    if size_bytes == 0:
        return "0 B"
    
    size_names = ["B", "KB", "MB", "GB"]
    i = 0
    size = float(size_bytes)
    
    while size >= 1024.0 and i < len(size_names) - 1:
        size /= 1024.0
        i += 1
    
    return f"{size:.1f} {size_names[i]}"


def parse_phone_number(phone: str) -> str:
    """
    Parse and normalize a phone number.
    
    Args:
        phone: Phone number string
        
    Returns:
        Normalized phone number
    """
    # Remove all non-digit characters
    digits_only = ''.join(filter(str.isdigit, phone))
    
    # Basic validation
    if len(digits_only) < 10:
        return phone  # Return original if too short
    
    # Format as (XXX) XXX-XXXX for US numbers
    if len(digits_only) == 10:
        return f"({digits_only[:3]}) {digits_only[3:6]}-{digits_only[6:]}"
    
    # For international numbers, just add + if needed
    if not phone.startswith('+'):
        return f"+{digits_only}"
    
    return phone


def extract_keywords(text: str) -> List[str]:
    """
    Extract keywords from text.
    
    Args:
        text: Text to extract keywords from
        
    Returns:
        List of keywords
    """
    # Simple keyword extraction - in production, you might use NLP libraries
    # Remove common words and extract meaningful terms
    common_words = {
        'the', 'a', 'an', 'and', 'or', 'but', 'in', 'on', 'at', 'to', 'for',
        'of', 'with', 'by', 'is', 'are', 'was', 'were', 'be', 'been', 'being',
        'have', 'has', 'had', 'do', 'does', 'did', 'will', 'would', 'could',
        'should', 'may', 'might', 'must', 'can', 'this', 'that', 'these', 'those'
    }
    
    # Split text into words and normalize
    words = text.lower().split()
    
    # Filter out common words and short words
    keywords = [
        word.strip('.,!?;:"\'()[]{}') 
        for word in words 
        if word not in common_words and len(word) > 2
    ]
    
    # Return unique keywords
    return list(set(keywords))


def calculate_resume_completion(resume_data: Dict[str, Any]) -> float:
    """
    Calculate completion percentage of a resume.
    
    Args:
        resume_data: Resume data dictionary
        
    Returns:
        Completion percentage (0.0 to 1.0)
    """
    required_sections = [
        'personal_info', 'summary', 'experience', 'education', 'skills'
    ]
    
    completed_sections = 0
    
    for section in required_sections:
        if section in resume_data and resume_data[section]:
            if section == 'personal_info':
                # Check for name, email, and phone
                personal_info = resume_data[section]
                if (personal_info.get('name') and 
                    personal_info.get('email') and 
                    personal_info.get('phone')):
                    completed_sections += 1
            elif section == 'summary':
                # Check if summary has meaningful content
                if len(resume_data[section].strip()) > 20:
                    completed_sections += 1
            elif section in ['experience', 'education', 'skills']:
                # Check if list has at least one item
                if isinstance(resume_data[section], list) and len(resume_data[section]) > 0:
                    completed_sections += 1
    
    return completed_sections / len(required_sections)


def sanitize_filename(filename: str) -> str:
    """
    Sanitize filename by removing or replacing unsafe characters.
    
    Args:
        filename: Original filename
        
    Returns:
        Sanitized filename
    """
    # Replace spaces with underscores
    filename = filename.replace(' ', '_')
    
    # Remove unsafe characters
    unsafe_chars = '<>:"/\\|?*'
    for char in unsafe_chars:
        filename = filename.replace(char, '')
    
    # Ensure filename doesn't start with a dot
    if filename.startswith('.'):
        filename = 'file_' + filename
    
    return filename


def create_response(success: bool, data: Any = None, error: Dict[str, str] = None) -> Dict[str, Any]:
    """
    Create a standardized API response.
    
    Args:
        success: Whether the operation was successful
        data: Response data (for successful responses)
        error: Error information (for failed responses)
        
    Returns:
        Standardized response dictionary
    """
    response = {
        'success': success,
        'timestamp': timezone.now().isoformat()
    }
    
    if success and data is not None:
        response.update(data)
    elif not success and error:
        response['error'] = error
    
    return response


def paginate_queryset(queryset, page: int = 1, per_page: int = 20):
    """
    Paginate a Django queryset.
    
    Args:
        queryset: Django queryset to paginate
        page: Page number (1-based)
        per_page: Number of items per page
        
    Returns:
        Dictionary with pagination info and results
    """
    from django.core.paginator import Paginator
    
    paginator = Paginator(queryset, per_page)
    
    try:
        page_obj = paginator.page(page)
    except:
        page_obj = paginator.page(1)
    
    return {
        'results': list(page_obj.object_list),
        'pagination': {
            'page': page_obj.number,
            'per_page': per_page,
            'total_pages': paginator.num_pages,
            'total_items': paginator.count,
            'has_next': page_obj.has_next(),
            'has_previous': page_obj.has_previous()
        }
    }


def deep_merge_dicts(dict1: Dict, dict2: Dict) -> Dict:
    """
    Deep merge two dictionaries.
    
    Args:
        dict1: First dictionary
        dict2: Second dictionary (takes precedence)
        
    Returns:
        Merged dictionary
    """
    result = dict1.copy()
    
    for key, value in dict2.items():
        if key in result and isinstance(result[key], dict) and isinstance(value, dict):
            result[key] = deep_merge_dicts(result[key], value)
        else:
            result[key] = value
    
    return result


def get_client_ip(request) -> str:
    """
    Get the client's IP address from the request.
    
    Args:
        request: Django request object
        
    Returns:
        Client IP address
    """
    x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
    if x_forwarded_for:
        ip = x_forwarded_for.split(',')[0].strip()
    else:
        ip = request.META.get('REMOTE_ADDR')
    
    return ip or '0.0.0.0'


def log_user_action(request, action: str, details: Dict[str, Any] = None):
    """
    Log a user action for audit purposes.
    
    Args:
        request: Django request object
        action: Action description
        details: Additional details about the action
    """
    import logging
    
    logger = logging.getLogger('user_actions')
    
    log_data = {
        'user': request.user.username if request.user.is_authenticated else 'Anonymous',
        'ip': get_client_ip(request),
        'action': action,
        'timestamp': timezone.now().isoformat()
    }
    
    if details:
        log_data['details'] = details
    
    logger.info(json.dumps(log_data))