"""
AI service for generating resume suggestions using Google's Gemini API.
"""
import logging
import json
from typing import List, Dict, Any
import google.generativeai as genai
from django.conf import settings

logger = logging.getLogger(__name__)


class AIService:
    """
    Service for generating AI-powered suggestions for resume improvement.
    Uses Google's Gemini API to analyze and suggest improvements.
    """
    
    def __init__(self):
        """Initialize the AI service with API key."""
        api_key = settings.GEMINI_API_KEY
        if not api_key:
            logger.warning("GEMINI_API_KEY not configured. AI suggestions will not work.")
            return
        
        try:
            genai.configure(api_key=api_key)
            self.model = genai.GenerativeModel(settings.GEMINI_MODEL)
            self.is_configured = True
        except Exception as e:
            logger.error(f"Failed to initialize Gemini API: {str(e)}")
            self.is_configured = False
    
    def generate_suggestions(self, resume, sections: List[str], focus_areas: List[str]) -> List[Dict[str, Any]]:
        """
        Generate AI suggestions for improving resume content.
        
        Args:
            resume: Resume object containing the resume data
            sections: List of sections to analyze (e.g., ['summary', 'experience'])
            focus_areas: List of focus areas (e.g., ['action_verbs', 'quantification'])
            
        Returns:
            List of suggestion dictionaries with details
        """
        if not self.is_configured:
            logger.warning("AI service not configured. Returning empty suggestions.")
            return []
        
        suggestions = []
        
        try:
            for section in sections:
                section_content = self._get_section_content(resume, section)
                if not section_content:
                    continue
                
                # Generate suggestions for this section
                section_suggestions = self._generate_section_suggestions(
                    section_content, section, focus_areas
                )
                suggestions.extend(section_suggestions)
            
            logger.info(f"Generated {len(suggestions)} suggestions for resume {resume.id}")
            return suggestions
            
        except Exception as e:
            logger.error(f"Error generating suggestions: {str(e)}")
            return []
    
    def _get_section_content(self, resume, section: str) -> str:
        """Extract content from a specific resume section."""
        if section == 'summary':
            return resume.summary or ""
        elif section == 'experience':
            # Convert experience list to text
            experiences = resume.experience or []
            content_parts = []
            for exp in experiences:
                if isinstance(exp, dict):
                    content_parts.append(f"{exp.get('position', '')} at {exp.get('company', '')}: {exp.get('description', '')}")
            return "\n".join(content_parts)
        elif section == 'education':
            # Convert education list to text
            education = resume.education or []
            content_parts = []
            for edu in education:
                if isinstance(edu, dict):
                    content_parts.append(f"{edu.get('degree', '')} from {edu.get('institution', '')}")
            return "\n".join(content_parts)
        elif section == 'skills':
            # Convert skills list to text
            skills = resume.skills or []
            if isinstance(skills, list):
                return ", ".join(skills)
            return str(skills)
        elif section == 'projects':
            # Convert projects list to text
            projects = resume.projects or []
            content_parts = []
            for proj in projects:
                if isinstance(proj, dict):
                    content_parts.append(f"{proj.get('name', '')}: {proj.get('description', '')}")
            return "\n".join(content_parts)
        
        return ""
    
    def _generate_section_suggestions(self, content: str, section: str, focus_areas: List[str]) -> List[Dict[str, Any]]:
        """Generate suggestions for a specific section."""
        if not content.strip():
            return []
        
        # Create prompt based on section and focus areas
        prompt = self._create_suggestion_prompt(content, section, focus_areas)
        
        try:
            response = self.model.generate_content(prompt)
            response_text = response.text
            
            # Parse the response to extract suggestions
            suggestions = self._parse_suggestions_response(response_text, section, content)
            return suggestions
            
        except Exception as e:
            logger.error(f"Error generating suggestions for {section}: {str(e)}")
            return []
    
    def _create_suggestion_prompt(self, content: str, section: str, focus_areas: List[str]) -> str:
        """Create a prompt for generating suggestions."""
        focus_areas_text = ", ".join(focus_areas)
        
        prompt = f"""
        Analyze the following resume {section} section and provide specific, actionable suggestions for improvement.
        
        Content to analyze:
        {content}
        
        Focus areas: {focus_areas_text}
        
        For each suggestion, provide:
        1. The original text that should be improved
        2. The suggested improved text
        3. A brief explanation of why this improvement is recommended
        4. The type of suggestion (e.g., 'action_verb', 'quantification', 'keyword', 'clarity')
        5. A confidence score (0.0 to 1.0) indicating how confident you are in this suggestion
        
        Format your response as a JSON array of objects with the following structure:
        [
            {{
                "original_text": "original text here",
                "suggested_text": "improved text here",
                "explanation": "explanation here",
                "suggestion_type": "action_verb",
                "confidence_score": 0.8
            }}
        ]
        
        Provide 3-5 high-quality suggestions that will make the resume more impactful and professional.
        """
        
        return prompt
    
    def _parse_suggestions_response(self, response_text: str, section: str, original_content: str) -> List[Dict[str, Any]]:
        """Parse the AI response to extract suggestions."""
        suggestions = []
        
        try:
            # Try to parse as JSON
            if response_text.strip().startswith('['):
                suggestions_data = json.loads(response_text)
            else:
                # Extract JSON from the response if it's wrapped in text
                start_idx = response_text.find('[')
                end_idx = response_text.rfind(']') + 1
                if start_idx != -1 and end_idx != -1:
                    json_str = response_text[start_idx:end_idx]
                    suggestions_data = json.loads(json_str)
                else:
                    logger.warning(f"Could not parse suggestions response for {section}")
                    return []
            
            # Process each suggestion
            for suggestion_data in suggestions_data:
                suggestion = {
                    'section': section,
                    'original_text': suggestion_data.get('original_text', ''),
                    'suggested_text': suggestion_data.get('suggested_text', ''),
                    'explanation': suggestion_data.get('explanation', ''),
                    'suggestion_type': suggestion_data.get('suggestion_type', ''),
                    'confidence_score': float(suggestion_data.get('confidence_score', 0.5))
                }
                suggestions.append(suggestion)
            
            return suggestions
            
        except json.JSONDecodeError as e:
            logger.error(f"Error parsing suggestions JSON: {str(e)}")
            return []
        except Exception as e:
            logger.error(f"Error processing suggestions: {str(e)}")
            return []
    
    def analyze_resume_strength(self, resume) -> Dict[str, Any]:
        """
        Analyze the overall strength of a resume.
        
        Args:
            resume: Resume object to analyze
            
        Returns:
            Dictionary with analysis results
        """
        if not self.is_configured:
            logger.warning("AI service not configured. Returning empty analysis.")
            return {}
        
        try:
            # Create a comprehensive prompt for resume analysis
            content = self._create_resume_content_text(resume)
            prompt = f"""
            Analyze the following resume and provide an overall assessment of its strength.
            
            Resume content:
            {content}
            
            Provide a JSON response with the following structure:
            {{
                "overall_score": 0.8,
                "strengths": ["strength1", "strength2"],
                "weaknesses": ["weakness1", "weakness2"],
                "section_scores": {{
                    "summary": 0.7,
                    "experience": 0.8,
                    "education": 0.9,
                    "skills": 0.6
                }},
                "recommendations": ["recommendation1", "recommendation2"]
            }}
            
            Scores should be between 0.0 and 1.0, where 1.0 is excellent.
            """
            
            response = self.model.generate_content(prompt)
            response_text = response.text
            
            # Parse the response
            if response_text.strip().startswith('{'):
                analysis = json.loads(response_text)
                return analysis
            else:
                # Extract JSON from the response if it's wrapped in text
                start_idx = response_text.find('{')
                end_idx = response_text.rfind('}') + 1
                if start_idx != -1 and end_idx != -1:
                    json_str = response_text[start_idx:end_idx]
                    return json.loads(json_str)
            
            return {}
            
        except Exception as e:
            logger.error(f"Error analyzing resume strength: {str(e)}")
            return {}
    
    def _create_resume_content_text(self, resume) -> str:
        """Create a text representation of the entire resume."""
        content_parts = []
        
        # Personal info
        if resume.personal_info:
            content_parts.append("Personal Information:")
            for key, value in resume.personal_info.items():
                content_parts.append(f"{key}: {value}")
            content_parts.append("")
        
        # Summary
        if resume.summary:
            content_parts.append("Summary:")
            content_parts.append(resume.summary)
            content_parts.append("")
        
        # Experience
        if resume.experience:
            content_parts.append("Experience:")
            for exp in resume.experience:
                if isinstance(exp, dict):
                    content_parts.append(f"- {exp.get('position', '')} at {exp.get('company', '')} ({exp.get('duration', '')})")
                    content_parts.append(f"  {exp.get('description', '')}")
            content_parts.append("")
        
        # Education
        if resume.education:
            content_parts.append("Education:")
            for edu in resume.education:
                if isinstance(edu, dict):
                    content_parts.append(f"- {edu.get('degree', '')} from {edu.get('institution', '')} ({edu.get('duration', '')})")
            content_parts.append("")
        
        # Skills
        if resume.skills:
            content_parts.append("Skills:")
            if isinstance(resume.skills, list):
                content_parts.append(", ".join(resume.skills))
            else:
                content_parts.append(str(resume.skills))
            content_parts.append("")
        
        # Projects
        if resume.projects:
            content_parts.append("Projects:")
            for proj in resume.projects:
                if isinstance(proj, dict):
                    content_parts.append(f"- {proj.get('name', '')}")
                    content_parts.append(f"  {proj.get('description', '')}")
        
        return "\n".join(content_parts)