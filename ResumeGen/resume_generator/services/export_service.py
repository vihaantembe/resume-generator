"""
Export service for generating PDF and Word documents from resumes.
"""
import os
import logging
from datetime import datetime, timedelta
from typing import Dict, Any, Optional
from django.conf import settings
from django.utils import timezone
from reportlab.lib.pagesizes import letter, A4
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from docx import Document
from docx.shared import Inches
from ..models import Resume, Export, User

logger = logging.getLogger(__name__)


class ExportService:
    """
    Service for exporting resumes to PDF and Word formats.
    """
    
    def __init__(self):
        """Initialize the export service."""
        # Ensure export directory exists
        self.export_dir = os.path.join(settings.MEDIA_ROOT, 'exports')
        os.makedirs(self.export_dir, exist_ok=True)
    
    def generate_pdf(self, resume: Resume, options: Dict[str, Any], user: User) -> Export:
        """
        Generate a PDF export of a resume.
        
        Args:
            resume: Resume object to export
            options: Export options (page_size, margins, etc.)
            user: User requesting the export
            
        Returns:
            Export object with file details
        """
        try:
            # Generate filename
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"resume_{resume.id}_{timestamp}.pdf"
            file_path = os.path.join('exports', filename)
            full_path = os.path.join(self.export_dir, filename)
            
            # Get page size from options
            page_size = A4 if options.get('page_size') == 'A4' else letter
            
            # Create PDF document
            doc = SimpleDocTemplate(
                full_path,
                pagesize=page_size,
                rightMargin=72,
                leftMargin=72,
                topMargin=72,
                bottomMargin=18
            )
            
            # Get styles
            styles = getSampleStyleSheet()
            title_style = ParagraphStyle(
                'CustomTitle',
                parent=styles['Heading1'],
                fontSize=18,
                spaceAfter=30,
                alignment=1  # Center alignment
            )
            heading_style = ParagraphStyle(
                'CustomHeading',
                parent=styles['Heading2'],
                fontSize=14,
                spaceAfter=12,
                spaceBefore=20
            )
            
            # Build content
            story = []
            
            # Title
            story.append(Paragraph(resume.title, title_style))
            story.append(Spacer(1, 12))
            
            # Personal information
            personal_info = resume.personal_info or {}
            if personal_info:
                contact_info = []
                if personal_info.get('name'):
                    contact_info.append(f"<b>{personal_info['name']}</b>")
                if personal_info.get('email'):
                    contact_info.append(personal_info['email'])
                if personal_info.get('phone'):
                    contact_info.append(personal_info['phone'])
                if personal_info.get('location'):
                    contact_info.append(personal_info['location'])
                
                if contact_info:
                    story.append(Paragraph(" | ".join(contact_info), styles['Normal']))
                    story.append(Spacer(1, 12))
            
            # Summary
            if resume.summary:
                story.append(Paragraph("Professional Summary", heading_style))
                story.append(Paragraph(resume.summary, styles['Normal']))
                story.append(Spacer(1, 12))
            
            # Experience
            if resume.experience:
                story.append(Paragraph("Work Experience", heading_style))
                for exp in resume.experience:
                    if isinstance(exp, dict):
                        position = exp.get('position', '')
                        company = exp.get('company', '')
                        duration = exp.get('duration', '')
                        description = exp.get('description', '')
                        
                        # Position and company
                        if position and company:
                            story.append(Paragraph(f"<b>{position}</b> at {company}", styles['Normal']))
                        elif position:
                            story.append(Paragraph(f"<b>{position}</b>", styles['Normal']))
                        
                        # Duration
                        if duration:
                            story.append(Paragraph(f"<i>{duration}</i>", styles['Normal']))
                        
                        # Description
                        if description:
                            story.append(Paragraph(description, styles['Normal']))
                        
                        story.append(Spacer(1, 6))
                
                story.append(Spacer(1, 12))
            
            # Education
            if resume.education:
                story.append(Paragraph("Education", heading_style))
                for edu in resume.education:
                    if isinstance(edu, dict):
                        degree = edu.get('degree', '')
                        institution = edu.get('institution', '')
                        duration = edu.get('duration', '')
                        
                        # Degree and institution
                        if degree and institution:
                            story.append(Paragraph(f"<b>{degree}</b> from {institution}", styles['Normal']))
                        elif degree:
                            story.append(Paragraph(f"<b>{degree}</b>", styles['Normal']))
                        
                        # Duration
                        if duration:
                            story.append(Paragraph(f"<i>{duration}</i>", styles['Normal']))
                        
                        story.append(Spacer(1, 6))
                
                story.append(Spacer(1, 12))
            
            # Skills
            if resume.skills:
                story.append(Paragraph("Skills", heading_style))
                if isinstance(resume.skills, list):
                    skills_text = ", ".join(resume.skills)
                else:
                    skills_text = str(resume.skills)
                story.append(Paragraph(skills_text, styles['Normal']))
                story.append(Spacer(1, 12))
            
            # Projects
            if resume.projects:
                story.append(Paragraph("Projects", heading_style))
                for proj in resume.projects:
                    if isinstance(proj, dict):
                        name = proj.get('name', '')
                        description = proj.get('description', '')
                        
                        # Project name
                        if name:
                            story.append(Paragraph(f"<b>{name}</b>", styles['Normal']))
                        
                        # Description
                        if description:
                            story.append(Paragraph(description, styles['Normal']))
                        
                        story.append(Spacer(1, 6))
            
            # Build PDF
            doc.build(story)
            
            # Get file size
            file_size = os.path.getsize(full_path)
            
            # Create export record
            export = Export.objects.create(
                resume=resume,
                user=user,
                format='pdf',
                file_path=file_path,
                file_size=file_size,
                expires_at=timezone.now() + timedelta(hours=24)  # Expires in 24 hours
            )
            
            logger.info(f"Generated PDF export for resume {resume.id}: {filename}")
            return export
            
        except Exception as e:
            logger.error(f"Error generating PDF export: {str(e)}")
            raise
    
    def generate_word(self, resume: Resume, options: Dict[str, Any], user: User) -> Export:
        """
        Generate a Word document export of a resume.
        
        Args:
            resume: Resume object to export
            options: Export options
            user: User requesting the export
            
        Returns:
            Export object with file details
        """
        try:
            # Generate filename
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"resume_{resume.id}_{timestamp}.docx"
            file_path = os.path.join('exports', filename)
            full_path = os.path.join(self.export_dir, filename)
            
            # Create Word document
            doc = Document()
            
            # Add title
            title = doc.add_heading(resume.title, 0)
            title.alignment = 1  # Center alignment
            
            # Add personal information
            personal_info = resume.personal_info or {}
            if personal_info:
                contact_para = doc.add_paragraph()
                contact_parts = []
                
                if personal_info.get('name'):
                    contact_parts.append(personal_info['name'])
                if personal_info.get('email'):
                    contact_parts.append(personal_info['email'])
                if personal_info.get('phone'):
                    contact_parts.append(personal_info['phone'])
                if personal_info.get('location'):
                    contact_parts.append(personal_info['location'])
                
                if contact_parts:
                    contact_para.add_run(" | ".join(contact_parts)).bold = True
                    contact_para.alignment = 1  # Center alignment
            
            doc.add_paragraph()  # Add spacing
            
            # Add summary
            if resume.summary:
                doc.add_heading('Professional Summary', level=1)
                doc.add_paragraph(resume.summary)
            
            # Add experience
            if resume.experience:
                doc.add_heading('Work Experience', level=1)
                for exp in resume.experience:
                    if isinstance(exp, dict):
                        position = exp.get('position', '')
                        company = exp.get('company', '')
                        duration = exp.get('duration', '')
                        description = exp.get('description', '')
                        
                        # Position and company
                        if position and company:
                            p = doc.add_paragraph()
                            p.add_run(f"{position} at {company}").bold = True
                        elif position:
                            doc.add_paragraph(position).bold = True
                        
                        # Duration
                        if duration:
                            p = doc.add_paragraph()
                            p.add_run(duration).italic = True
                        
                        # Description
                        if description:
                            doc.add_paragraph(description)
                        
                        doc.add_paragraph()  # Add spacing
            
            # Add education
            if resume.education:
                doc.add_heading('Education', level=1)
                for edu in resume.education:
                    if isinstance(edu, dict):
                        degree = edu.get('degree', '')
                        institution = edu.get('institution', '')
                        duration = edu.get('duration', '')
                        
                        # Degree and institution
                        if degree and institution:
                            p = doc.add_paragraph()
                            p.add_run(f"{degree} from {institution}").bold = True
                        elif degree:
                            doc.add_paragraph(degree).bold = True
                        
                        # Duration
                        if duration:
                            p = doc.add_paragraph()
                            p.add_run(duration).italic = True
                        
                        doc.add_paragraph()  # Add spacing
            
            # Add skills
            if resume.skills:
                doc.add_heading('Skills', level=1)
                if isinstance(resume.skills, list):
                    skills_text = ", ".join(resume.skills)
                else:
                    skills_text = str(resume.skills)
                doc.add_paragraph(skills_text)
            
            # Add projects
            if resume.projects:
                doc.add_heading('Projects', level=1)
                for proj in resume.projects:
                    if isinstance(proj, dict):
                        name = proj.get('name', '')
                        description = proj.get('description', '')
                        
                        # Project name
                        if name:
                            doc.add_paragraph(name).bold = True
                        
                        # Description
                        if description:
                            doc.add_paragraph(description)
                        
                        doc.add_paragraph()  # Add spacing
            
            # Save document
            doc.save(full_path)
            
            # Get file size
            file_size = os.path.getsize(full_path)
            
            # Create export record
            export = Export.objects.create(
                resume=resume,
                user=user,
                format='docx',
                file_path=file_path,
                file_size=file_size,
                expires_at=timezone.now() + timedelta(hours=24)  # Expires in 24 hours
            )
            
            logger.info(f"Generated Word export for resume {resume.id}: {filename}")
            return export
            
        except Exception as e:
            logger.error(f"Error generating Word export: {str(e)}")
            raise
    
    def get_export_by_id(self, export_id: str, user: User) -> Optional[Export]:
        """
        Get an export by ID for a specific user.
        
        Args:
            export_id: ID of the export
            user: User requesting the export
            
        Returns:
            Export object or None if not found
        """
        try:
            return Export.objects.get(id=export_id, user=user)
        except Export.DoesNotExist:
            logger.warning(f"Export not found: {export_id}")
            return None
        except Exception as e:
            logger.error(f"Error getting export: {str(e)}")
            return None
    
    def get_user_exports(self, user: User) -> list:
        """
        Get all exports for a user.
        
        Args:
            user: User to get exports for
            
        Returns:
            List of Export objects
        """
        try:
            return Export.objects.filter(user=user).order_by('-created_at')
        except Exception as e:
            logger.error(f"Error getting user exports: {str(e)}")
            return []
    
    def cleanup_expired_exports(self) -> int:
        """
        Clean up expired exports.
        
        Returns:
            Number of exports cleaned up
        """
        try:
            now = timezone.now()
            expired_exports = Export.objects.filter(expires_at__lt=now)
            count = expired_exports.count()
            
            # Delete files
            for export in expired_exports:
                try:
                    file_path = os.path.join(settings.MEDIA_ROOT, export.file_path)
                    if os.path.exists(file_path):
                        os.remove(file_path)
                except Exception as e:
                    logger.error(f"Error deleting export file {export.file_path}: {str(e)}")
            
            # Delete database records
            expired_exports.delete()
            
            logger.info(f"Cleaned up {count} expired exports")
            return count
            
        except Exception as e:
            logger.error(f"Error cleaning up expired exports: {str(e)}")
            return 0