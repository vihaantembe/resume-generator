"""
Template service for managing resume templates.
"""
import logging
from typing import Dict, Any, List
from django.conf import settings
from ..models import Template, Resume

logger = logging.getLogger(__name__)


class TemplateService:
    """
    Service for managing resume templates and applying them to resumes.
    """
    
    def __init__(self):
        """Initialize the template service."""
        pass
    
    def get_all_templates(self, active_only=True) -> List[Template]:
        """
        Get all available templates.
        
        Args:
            active_only: If True, only return active templates
            
        Returns:
            List of Template objects
        """
        try:
            if active_only:
                return Template.objects.filter(is_active=True).order_by('name')
            else:
                return Template.objects.all().order_by('name')
        except Exception as e:
            logger.error(f"Error getting templates: {str(e)}")
            return []
    
    def get_template_by_id(self, template_id: str) -> Template:
        """
        Get a template by ID.
        
        Args:
            template_id: The ID of the template
            
        Returns:
            Template object or None if not found
        """
        try:
            return Template.objects.get(id=template_id, is_active=True)
        except Template.DoesNotExist:
            logger.warning(f"Template not found: {template_id}")
            return None
        except Exception as e:
            logger.error(f"Error getting template: {str(e)}")
            return None
    
    def apply_template_to_resume(self, resume: Resume, template: Template) -> bool:
        """
        Apply a template to a resume.
        
        Args:
            resume: Resume object to apply template to
            template: Template object to apply
            
        Returns:
            True if successful, False otherwise
        """
        try:
            resume.template = template
            resume.save()
            logger.info(f"Applied template {template.name} to resume {resume.title}")
            return True
        except Exception as e:
            logger.error(f"Error applying template: {str(e)}")
            return False
    
    def render_resume_with_template(self, resume: Resume) -> str:
        """
        Render a resume with its template's HTML structure and CSS.
        
        Args:
            resume: Resume object to render
            
        Returns:
            Rendered HTML string
        """
        try:
            template = resume.template
            if not template:
                # Use a default template if none is assigned
                template = self._get_default_template()
            
            # Prepare template context
            context = self._prepare_template_context(resume)
            
            # Render the HTML
            html_content = template.html_structure
            
            # Replace placeholders with actual content
            html_content = self._replace_placeholders(html_content, context)
            
            # Add CSS styles
            styled_html = f"""
            <!DOCTYPE html>
            <html>
            <head>
                <meta charset="UTF-8">
                <meta name="viewport" content="width=device-width, initial-scale=1.0">
                <title>{resume.title}</title>
                <style>
                    {template.css_styles}
                </style>
            </head>
            <body>
                {html_content}
            </body>
            </html>
            """
            
            return styled_html
            
        except Exception as e:
            logger.error(f"Error rendering resume: {str(e)}")
            return f"<html><body><h1>Error rendering resume</h1><p>{str(e)}</p></body></html>"
    
    def _get_default_template(self) -> Template:
        """Get or create a default template."""
        try:
            template = Template.objects.filter(name="Default Template").first()
            if template:
                return template
            
            # Create a default template if none exists
            default_css = """
            body {
                font-family: Arial, sans-serif;
                line-height: 1.6;
                margin: 0;
                padding: 20px;
                color: #333;
                max-width: 800px;
                margin: 0 auto;
            }
            h1 {
                color: #2c3e50;
                border-bottom: 2px solid #3498db;
                padding-bottom: 10px;
            }
            h2 {
                color: #34495e;
                margin-top: 30px;
            }
            .contact-info {
                margin-bottom: 20px;
            }
            .section {
                margin-bottom: 25px;
            }
            .experience-item, .education-item {
                margin-bottom: 15px;
            }
            .skills-list {
                list-style-type: none;
                padding: 0;
            }
            .skills-list li {
                display: inline-block;
                background: #f8f9fa;
                padding: 5px 10px;
                margin: 2px;
                border-radius: 3px;
            }
            """
            
            default_html = """
            <h1>{{ personal_info.name }}</h1>
            
            <div class="contact-info">
                <p>{{ personal_info.email }} | {{ personal_info.phone }} | {{ personal_info.location }}</p>
            </div>
            
            {% if summary %}
            <div class="section">
                <h2>Professional Summary</h2>
                <p>{{ summary }}</p>
            </div>
            {% endif %}
            
            {% if experience %}
            <div class="section">
                <h2>Work Experience</h2>
                {% for exp in experience %}
                <div class="experience-item">
                    <h3>{{ exp.position }} at {{ exp.company }}</h3>
                    <p><em>{{ exp.duration }}</em></p>
                    <p>{{ exp.description }}</p>
                </div>
                {% endfor %}
            </div>
            {% endif %}
            
            {% if education %}
            <div class="section">
                <h2>Education</h2>
                {% for edu in education %}
                <div class="education-item">
                    <h3>{{ edu.degree }} from {{ edu.institution }}</h3>
                    <p><em>{{ edu.duration }}</em></p>
                </div>
                {% endfor %}
            </div>
            {% endif %}
            
            {% if skills %}
            <div class="section">
                <h2>Skills</h2>
                <ul class="skills-list">
                    {% for skill in skills %}
                    <li>{{ skill }}</li>
                    {% endfor %}
                </ul>
            </div>
            {% endif %}
            
            {% if projects %}
            <div class="section">
                <h2>Projects</h2>
                {% for project in projects %}
                <div class="project-item">
                    <h3>{{ project.name }}</h3>
                    <p>{{ project.description }}</p>
                </div>
                {% endfor %}
            </div>
            {% endif %}
            """
            
            template = Template.objects.create(
                name="Default Template",
                description="A clean, professional template",
                css_styles=default_css,
                html_structure=default_html,
                is_active=True
            )
            
            return template
            
        except Exception as e:
            logger.error(f"Error creating default template: {str(e)}")
            return None
    
    def _prepare_template_context(self, resume: Resume) -> Dict[str, Any]:
        """Prepare context data for template rendering."""
        context = {
            'title': resume.title,
            'personal_info': resume.personal_info or {},
            'summary': resume.summary,
            'experience': resume.experience or [],
            'education': resume.education or [],
            'skills': resume.skills or [],
            'projects': resume.projects or []
        }
        
        return context
    
    def _replace_placeholders(self, html_content: str, context: Dict[str, Any]) -> str:
        """Replace template placeholders with actual content."""
        # This is a simple placeholder replacement
        # In a more sophisticated implementation, you might use Django's template engine
        
        # Replace simple variables
        html_content = html_content.replace('{{ title }}', context.get('title', ''))
        
        # Replace personal info
        personal_info = context.get('personal_info', {})
        html_content = html_content.replace('{{ personal_info.name }}', personal_info.get('name', ''))
        html_content = html_content.replace('{{ personal_info.email }}', personal_info.get('email', ''))
        html_content = html_content.replace('{{ personal_info.phone }}', personal_info.get('phone', ''))
        html_content = html_content.replace('{{ personal_info.location }}', personal_info.get('location', ''))
        
        # Replace summary
        html_content = html_content.replace('{{ summary }}', context.get('summary', ''))
        
        # Handle conditional blocks
        if context.get('summary'):
            html_content = html_content.replace('{% if summary %}', '')
            html_content = html_content.replace('{% endif %}', '')
        else:
            # Remove the entire conditional block
            import re
            pattern = r'{% if summary %}.*?{% endif %}'
            html_content = re.sub(pattern, '', html_content, flags=re.DOTALL)
        
        # Handle loops (simplified)
        if context.get('experience'):
            exp_items = ""
            for exp in context['experience']:
                exp_items += f"""
                <div class="experience-item">
                    <h3>{exp.get('position', '')} at {exp.get('company', '')}</h3>
                    <p><em>{exp.get('duration', '')}</em></p>
                    <p>{exp.get('description', '')}</p>
                </div>
                """
            
            import re
            pattern = r'{% for exp in experience %}.*?{% endfor %}'
            html_content = re.sub(pattern, exp_items, html_content, flags=re.DOTALL)
        else:
            import re
            pattern = r'{% for exp in experience %}.*?{% endfor %}'
            html_content = re.sub(pattern, '', html_content, flags=re.DOTALL)
        
        # Similar replacements for education, skills, and projects would go here
        # This is a simplified implementation
        
        return html_content
    
    def create_template(self, name: str, description: str, css_styles: str, html_structure: str, 
                      thumbnail: str = "", is_premium: bool = False) -> Template:
        """
        Create a new template.
        
        Args:
            name: Template name
            description: Template description
            css_styles: CSS styles for the template
            html_structure: HTML structure for the template
            thumbnail: Path to thumbnail image
            is_premium: Whether this is a premium template
            
        Returns:
            Created Template object
        """
        try:
            template = Template.objects.create(
                name=name,
                description=description,
                css_styles=css_styles,
                html_structure=html_structure,
                thumbnail=thumbnail,
                is_premium=is_premium,
                is_active=True
            )
            
            logger.info(f"Created new template: {name}")
            return template
            
        except Exception as e:
            logger.error(f"Error creating template: {str(e)}")
            return None
    
    def update_template(self, template_id: str, **kwargs) -> bool:
        """
        Update an existing template.
        
        Args:
            template_id: ID of the template to update
            **kwargs: Fields to update
            
        Returns:
            True if successful, False otherwise
        """
        try:
            template = Template.objects.get(id=template_id)
            
            for field, value in kwargs.items():
                if hasattr(template, field):
                    setattr(template, field, value)
            
            template.save()
            logger.info(f"Updated template: {template_id}")
            return True
            
        except Template.DoesNotExist:
            logger.warning(f"Template not found for update: {template_id}")
            return False
        except Exception as e:
            logger.error(f"Error updating template: {str(e)}")
            return False
    
    def delete_template(self, template_id: str) -> bool:
        """
        Delete a template (soft delete by setting is_active=False).
        
        Args:
            template_id: ID of the template to delete
            
        Returns:
            True if successful, False otherwise
        """
        try:
            template = Template.objects.get(id=template_id)
            template.is_active = False
            template.save()
            logger.info(f"Soft deleted template: {template_id}")
            return True
            
        except Template.DoesNotExist:
            logger.warning(f"Template not found for deletion: {template_id}")
            return False
        except Exception as e:
            logger.error(f"Error deleting template: {str(e)}")
            return False