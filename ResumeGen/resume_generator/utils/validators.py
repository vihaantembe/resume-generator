"""
Validation utilities for resume_generator project.
"""
import re
from django.core.exceptions import ValidationError
from django.core.validators import RegexValidator
from django.utils.translation import gettext_lazy as _


def validate_email(value):
    """Custom email validator."""
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    if not re.match(pattern, value):
        raise ValidationError(_('Enter a valid email address.'))


def validate_phone(value):
    """Custom phone number validator."""
    # Remove all non-digit characters
    digits_only = re.sub(r'\D', '', value)
    
    # Check if it has a reasonable number of digits (10-15)
    if not (10 <= len(digits_only) <= 15):
        raise ValidationError(_('Enter a valid phone number with 10-15 digits.'))


def validate_name(value):
    """Custom name validator."""
    if not value or len(value.strip()) < 2:
        raise ValidationError(_('Name must be at least 2 characters long.'))
    
    if len(value) > 100:
        raise ValidationError(_('Name cannot exceed 100 characters.'))
    
    # Check for valid characters (letters, spaces, hyphens, apostrophes)
    pattern = r'^[a-zA-Z\s\'\-]+$'
    if not re.match(pattern, value):
        raise ValidationError(_('Name can only contain letters, spaces, hyphens, and apostrophes.'))


def validate_resume_title(value):
    """Custom resume title validator."""
    if not value or len(value.strip()) < 5:
        raise ValidationError(_('Resume title must be at least 5 characters long.'))
    
    if len(value) > 200:
        raise ValidationError(_('Resume title cannot exceed 200 characters.'))


def validate_summary(value):
    """Custom summary validator."""
    if len(value) > 500:
        raise ValidationError(_('Summary cannot exceed 500 characters.'))


def validate_experience_item(value):
    """Custom experience item validator."""
    if len(value) > 1000:
        raise ValidationError(_('Experience description cannot exceed 1000 characters.'))


def validate_skill(value):
    """Custom skill validator."""
    if not value or len(value.strip()) < 2:
        raise ValidationError(_('Skill must be at least 2 characters long.'))
    
    if len(value) > 50:
        raise ValidationError(_('Skill cannot exceed 50 characters.'))


def validate_project_description(value):
    """Custom project description validator."""
    if len(value) > 1000:
        raise ValidationError(_('Project description cannot exceed 1000 characters.'))


def validate_chat_message(value):
    """Custom chat message validator."""
    if not value or len(value.strip()) < 1:
        raise ValidationError(_('Message cannot be empty.'))
    
    if len(value) > 1000:
        raise ValidationError(_('Message cannot exceed 1000 characters.'))


# Regex validators for use in models
phone_validator = RegexValidator(
    regex=r'^[\d\s\-\+\(\)]+$',
    message=_('Phone number can only contain digits, spaces, hyphens, plus sign, and parentheses.')
)

name_validator = RegexValidator(
    regex=r'^[a-zA-Z\s\'\-]+$',
    message=_('Name can only contain letters, spaces, hyphens, and apostrophes.')
)