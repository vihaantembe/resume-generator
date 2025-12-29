"""
Unit tests for the AI service.
"""

import unittest
from unittest.mock import patch, MagicMock
from resume_generator.services.ai_service import AIService


class AIServiceTestCase(unittest.TestCase):
    """Test case for AIService."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.ai_service = AIService()
    
    def test_init(self):
        """Test AIService initialization."""
        self.assertIsNotNone(self.ai_service)
    
    @patch('resume_generator.services.ai_service.requests.post')
    def test_analyze_content_success(self, mock_post):
        """Test successful content analysis."""
        # Mock API response
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.json.return_value = {
            "suggestions": [
                {
                    "type": "improvement",
                    "original": "I am a software engineer",
                    "suggested": "Experienced software engineer",
                    "confidence": 0.85
                }
            ]
        }
        mock_post.return_value = mock_response
        
        # Test the method
        result = self.ai_service.analyze_content("I am a software engineer")
        
        # Verify result
        self.assertEqual(len(result), 1)
        self.assertEqual(result[0]["type"], "improvement")
        self.assertEqual(result[0]["suggested"], "Experienced software engineer")
    
    @patch('resume_generator.services.ai_service.requests.post')
    def test_analyze_content_api_error(self, mock_post):
        """Test API error handling."""
        # Mock API error
        mock_response = MagicMock()
        mock_response.status_code = 400
        mock_response.json.return_value = {"error": "Invalid request"}
        mock_post.return_value = mock_response
        
        # Test the method
        with self.assertRaises(Exception):
            self.ai_service.analyze_content("test content")
    
    def test_analyze_content_empty_input(self):
        """Test handling of empty input."""
        result = self.ai_service.analyze_content("")
        self.assertEqual(result, [])
    
    def test_categorize_suggestion(self):
        """Test suggestion categorization."""
        # Test different types of suggestions
        grammar_suggestion = self.ai_service._categorize_suggestion("Fix grammar")
        self.assertEqual(grammar_suggestion, "grammar")
        
        style_suggestion = self.ai_service._categorize_suggestion("Improve style")
        self.assertEqual(style_suggestion, "style")
        
        content_suggestion = self.ai_service._categorize_suggestion("Add more content")
        self.assertEqual(content_suggestion, "content")
        
        # Default case
        other_suggestion = self.ai_service._categorize_suggestion("Random suggestion")
        self.assertEqual(other_suggestion, "general")
    
    def test_calculate_confidence(self):
        """Test confidence score calculation."""
        # Test with clear improvement
        high_confidence = self.ai_service._calculate_confidence(
            "I am a software engineer",
            "Senior software engineer with 5+ years experience"
        )
        self.assertGreater(high_confidence, 0.7)
        
        # Test with minor change
        low_confidence = self.ai_service._calculate_confidence(
            "Software engineer",
            "Software Engineer"
        )
        self.assertLess(low_confidence, 0.5)
    
    def test_filter_suggestions(self):
        """Test suggestion filtering."""
        suggestions = [
            {"type": "improvement", "confidence": 0.9},
            {"type": "improvement", "confidence": 0.5},
            {"type": "grammar", "confidence": 0.3}
        ]
        
        # Filter by confidence threshold
        filtered = self.ai_service._filter_suggestions(suggestions, min_confidence=0.6)
        self.assertEqual(len(filtered), 1)
        self.assertEqual(filtered[0]["confidence"], 0.9)
        
        # Filter by type
        filtered_by_type = self.ai_service._filter_suggestions(suggestions, suggestion_type="grammar")
        self.assertEqual(len(filtered_by_type), 1)
        self.assertEqual(filtered_by_type[0]["type"], "grammar")
    
    def test_format_suggestion(self):
        """Test suggestion formatting."""
        suggestion = {
            "type": "improvement",
            "original": "I am a software engineer",
            "suggested": "Experienced software engineer",
            "confidence": 0.85
        }
        
        formatted = self.ai_service._format_suggestion(suggestion)
        self.assertIn("id", formatted)
        self.assertIn("reason", formatted)
        self.assertEqual(formatted["type"], "improvement")
        self.assertEqual(formatted["confidence"], 0.85)


if __name__ == '__main__':
    unittest.main()