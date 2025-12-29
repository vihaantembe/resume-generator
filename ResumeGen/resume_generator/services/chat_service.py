"""
Chat service for handling conversation flow and context.
"""
import logging
import uuid
from django.utils import timezone
from ..models import Conversation

logger = logging.getLogger(__name__)


class ChatService:
    """
    Service for managing chat conversations with users.
    Handles conversation flow, context tracking, and message processing.
    """
    
    # Conversation flow states
    STEPS = [
        'welcome',
        'personal_info_name',
        'personal_info_contact',
        'personal_info_location',
        'summary',
        'experience_company',
        'experience_position',
        'experience_duration',
        'experience_description',
        'more_experience',
        'education_institution',
        'education_degree',
        'education_duration',
        'more_education',
        'skills',
        'projects',
        'review',
        'completed'
    ]
    
    def __init__(self):
        self.current_step_index = 0
    
    def get_welcome_message(self):
        """Get the initial welcome message."""
        return "Welcome! I'll help you create a professional resume. Let's start with your basic information. What's your full name?"
    
    def process_message(self, conversation, user_message):
        """
        Process a user message and generate a response.
        
        Args:
            conversation: Conversation object
            user_message: String message from user
            
        Returns:
            Dictionary with response data including message, next step, and context updates
        """
        try:
            current_step = conversation.current_step
            context = conversation.context
            
            # Process based on current step
            if current_step == 'welcome':
                return self._process_name(conversation, user_message, context)
            elif current_step == 'personal_info_name':
                return self._process_contact(conversation, user_message, context)
            elif current_step == 'personal_info_contact':
                return self._process_location(conversation, user_message, context)
            elif current_step == 'personal_info_location':
                return self._process_summary(conversation, user_message, context)
            elif current_step == 'summary':
                return self._process_experience_company(conversation, user_message, context)
            elif current_step == 'experience_company':
                return self._process_experience_position(conversation, user_message, context)
            elif current_step == 'experience_position':
                return self._process_experience_duration(conversation, user_message, context)
            elif current_step == 'experience_duration':
                return self._process_experience_description(conversation, user_message, context)
            elif current_step == 'experience_description':
                return self._process_more_experience(conversation, user_message, context)
            elif current_step == 'more_experience':
                if user_message.lower() in ['yes', 'y']:
                    return self._process_experience_company(conversation, user_message, context)
                else:
                    return self._process_education_institution(conversation, user_message, context)
            elif current_step == 'education_institution':
                return self._process_education_degree(conversation, user_message, context)
            elif current_step == 'education_degree':
                return self._process_education_duration(conversation, user_message, context)
            elif current_step == 'education_duration':
                return self._process_more_education(conversation, user_message, context)
            elif current_step == 'more_education':
                if user_message.lower() in ['yes', 'y']:
                    return self._process_education_institution(conversation, user_message, context)
                else:
                    return self._process_skills(conversation, user_message, context)
            elif current_step == 'skills':
                return self._process_projects(conversation, user_message, context)
            elif current_step == 'projects':
                return self._process_review(conversation, user_message, context)
            elif current_step == 'review':
                return self._process_completion(conversation, user_message, context)
            else:
                # Default response for unknown steps
                return {
                    'message': "I'm not sure how to respond to that. Let's continue with your resume.",
                    'current_step': current_step,
                    'context': context
                }
                
        except Exception as e:
            logger.error(f"Error processing message: {str(e)}")
            return {
                'message': "I'm having trouble processing your response. Let's try again.",
                'current_step': conversation.current_step,
                'context': conversation.context
            }
    
    def _process_name(self, conversation, user_message, context):
        """Process user's name."""
        name = user_message.strip()
        context['name'] = name
        
        # Update resume personal_info
        resume_update = {
            'personal_info': {'name': name}
        }
        
        return {
            'message': f"Thanks, {name}! Now what's your email address and phone number?",
            'current_step': 'personal_info_contact',
            'context': context,
            'resume_update': resume_update
        }
    
    def _process_contact(self, conversation, user_message, context):
        """Process user's contact information."""
        contact_info = user_message.strip()
        
        # Simple parsing - in production, you'd want more sophisticated parsing
        parts = contact_info.split()
        email = None
        phone = None
        
        for part in parts:
            if '@' in part:
                email = part
            elif any(c.isdigit() for c in part):
                phone = part
        
        context['email'] = email or contact_info
        context['phone'] = phone or "Not provided"
        
        # Update resume personal_info
        resume_update = {
            'personal_info': {
                'name': context.get('name', ''),
                'email': context['email'],
                'phone': context['phone']
            }
        }
        
        return {
            'message': "Great! Finally, what's your location (city, state)?",
            'current_step': 'personal_info_location',
            'context': context,
            'resume_update': resume_update
        }
    
    def _process_location(self, conversation, user_message, context):
        """Process user's location."""
        location = user_message.strip()
        context['location'] = location
        
        # Update resume personal_info
        resume_update = {
            'personal_info': {
                'name': context.get('name', ''),
                'email': context.get('email', ''),
                'phone': context.get('phone', ''),
                'location': location
            }
        }
        
        return {
            'message': "Perfect! Now let's work on your professional summary. In 2-3 sentences, describe your professional background and key strengths.",
            'current_step': 'summary',
            'context': context,
            'resume_update': resume_update
        }
    
    def _process_summary(self, conversation, user_message, context):
        """Process user's professional summary."""
        summary = user_message.strip()
        context['summary'] = summary
        
        return {
            'message': "Great summary! Now let's add your work experience. What's the name of the company you worked at?",
            'current_step': 'experience_company',
            'context': context,
            'resume_update': {'summary': summary}
        }
    
    def _process_experience_company(self, conversation, user_message, context):
        """Process company name for experience."""
        company = user_message.strip()
        
        # Initialize experience list if not exists
        if 'experiences' not in context:
            context['experiences'] = []
        
        # Create new experience entry
        context['current_experience'] = {'company': company}
        
        return {
            'message': f"Thanks! What was your position/title at {company}?",
            'current_step': 'experience_position',
            'context': context
        }
    
    def _process_experience_position(self, conversation, user_message, context):
        """Process position for experience."""
        position = user_message.strip()
        context['current_experience']['position'] = position
        
        return {
            'message': "Great! When did you work there? (e.g., 2020-2023 or Jan 2020 - Dec 2022)",
            'current_step': 'experience_duration',
            'context': context
        }
    
    def _process_experience_duration(self, conversation, user_message, context):
        """Process duration for experience."""
        duration = user_message.strip()
        context['current_experience']['duration'] = duration
        
        return {
            'message': "Perfect! Now describe your key responsibilities and achievements at this position. Focus on what you accomplished.",
            'current_step': 'experience_description',
            'context': context
        }
    
    def _process_experience_description(self, conversation, user_message, context):
        """Process description for experience."""
        description = user_message.strip()
        context['current_experience']['description'] = description
        
        # Add the completed experience to the list
        if 'experiences' not in context:
            context['experiences'] = []
        
        context['experiences'].append(context['current_experience'])
        
        # Update resume experience
        resume_update = {
            'experience': context['experiences']
        }
        
        return {
            'message': "Great! Do you have more work experience to add? (yes/no)",
            'current_step': 'more_experience',
            'context': context,
            'resume_update': resume_update
        }
    
    def _process_more_experience(self, conversation, user_message, context):
        """Process whether user has more experience."""
        # This is handled in the main process_message method
        return {
            'message': "Let's continue with your education.",
            'current_step': 'education_institution',
            'context': context
        }
    
    def _process_education_institution(self, conversation, user_message, context):
        """Process education institution."""
        institution = user_message.strip()
        
        # Initialize education list if not exists
        if 'education' not in context:
            context['education'] = []
        
        # Create new education entry
        context['current_education'] = {'institution': institution}
        
        return {
            'message': f"Great! What degree did you earn at {institution}?",
            'current_step': 'education_degree',
            'context': context
        }
    
    def _process_education_degree(self, conversation, user_message, context):
        """Process education degree."""
        degree = user_message.strip()
        context['current_education']['degree'] = degree
        
        return {
            'message': "When did you attend? (e.g., 2016-2020)",
            'current_step': 'education_duration',
            'context': context
        }
    
    def _process_education_duration(self, conversation, user_message, context):
        """Process education duration."""
        duration = user_message.strip()
        context['current_education']['duration'] = duration
        
        # Add the completed education to the list
        if 'education' not in context:
            context['education'] = []
        
        context['education'].append(context['current_education'])
        
        # Update resume education
        resume_update = {
            'education': context['education']
        }
        
        return {
            'message': "Great! Do you have more education to add? (yes/no)",
            'current_step': 'more_education',
            'context': context,
            'resume_update': resume_update
        }
    
    def _process_more_education(self, conversation, user_message, context):
        """Process whether user has more education."""
        # This is handled in the main process_message method
        return {
            'message': "Now let's add your skills. List your key technical and professional skills, separated by commas.",
            'current_step': 'skills',
            'context': context
        }
    
    def _process_skills(self, conversation, user_message, context):
        """Process user's skills."""
        skills_text = user_message.strip()
        skills = [skill.strip() for skill in skills_text.split(',')]
        context['skills'] = skills
        
        # Update resume skills
        resume_update = {
            'skills': skills
        }
        
        return {
            'message': "Great! Finally, tell me about any notable projects you'd like to include in your resume.",
            'current_step': 'projects',
            'context': context,
            'resume_update': resume_update
        }
    
    def _process_projects(self, conversation, user_message, context):
        """Process user's projects."""
        projects_text = user_message.strip()
        
        # Simple parsing - in production, you'd want more structured input
        projects = []
        if projects_text:
            projects.append({
                'name': 'Project',
                'description': projects_text
            })
        
        context['projects'] = projects
        
        # Update resume projects
        resume_update = {
            'projects': projects
        }
        
        return {
            'message': "Excellent! I've collected all your information. Would you like to review your resume before we finish? (yes/no)",
            'current_step': 'review',
            'context': context,
            'resume_update': resume_update
        }
    
    def _process_review(self, conversation, user_message, context):
        """Process user's review decision."""
        if user_message.lower() in ['yes', 'y']:
            # Generate a summary of the resume
            name = context.get('name', 'Your Name')
            return {
                'message': f"Here's a summary of your resume, {name}:\n\n"
                          f"Name: {name}\n"
                          f"Email: {context.get('email', 'Not provided')}\n"
                          f"Phone: {context.get('phone', 'Not provided')}\n"
                          f"Location: {context.get('location', 'Not provided')}\n\n"
                          f"Summary: {context.get('summary', 'Not provided')}\n\n"
                          f"Experience: {len(context.get('experiences', []))} positions\n"
                          f"Education: {len(context.get('education', []))} institutions\n"
                          f"Skills: {', '.join(context.get('skills', []))}\n\n"
                          f"Does this look correct? (yes/no)",
                'current_step': 'completed',
                'context': context
            }
        else:
            return {
                'message': "Your resume is ready! You can now edit it, apply templates, and export it.",
                'current_step': 'completed',
                'context': context
            }
    
    def _process_completion(self, conversation, user_message, context):
        """Process completion of the conversation."""
        if user_message.lower() in ['yes', 'y']:
            # Mark conversation as completed
            conversation.is_completed = True
            conversation.save()
            
            return {
                'message': "Perfect! Your resume is now complete. You can edit it, apply different templates, and export it in various formats.",
                'current_step': 'completed',
                'context': context
            }
        else:
            return {
                'message': "No problem! You can always edit your resume later to make changes.",
                'current_step': 'completed',
                'context': context
            }