"""
AI service for Premier League News Bot.
Handles OpenAI GPT interactions for content summarization.
"""

import logging
from typing import Optional, List
from openai import OpenAI

from models import GPTSummaryRequest
from config import OpenAIConfig
from exceptions import APIKeyError, SummarizationError

logger = logging.getLogger(__name__)


class AIService:
    """
    Service for AI-powered content summarization.
    """
    
    def __init__(self, config: OpenAIConfig):
        """
        Initialize AI service.
        
        Args:
            config: OpenAI configuration
            
        Raises:
            APIKeyError: If API key is not configured
        """
        if not config.is_configured():
            raise APIKeyError("OpenAI API key not configured")
        
        self.config = config
        self.client = OpenAI(api_key=config.api_key)
        logger.info("AI service initialized")
    
    def summarize_news(self, request: GPTSummaryRequest) -> str:
        """
        Summarize news content using GPT.
        
        Args:
            request: Summary request with content and parameters
            
        Returns:
            Summarized news content
            
        Raises:
            SummarizationError: If summarization fails
        """
        logger.info(f"Summarizing news from {request.source_name}")
        
        try:
            # Generate prompts
            system_prompt = request.get_system_prompt()
            user_prompt = f"""
            Summarize Premier League news from this website:
            
            {request.content}
            """
            
            # Call OpenAI API
            response = self.client.chat.completions.create(
                model=self.config.model,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt}
                ],
                temperature=self.config.temperature,
                max_tokens=self.config.max_tokens
            )
            
            summary = response.choices[0].message.content
            logger.info(f"Successfully summarized news from {request.source_name}")
            
            return summary
            
        except Exception as e:
            logger.error(f"Failed to summarize news from {request.source_name}: {e}")
            raise SummarizationError(request.source_name, str(e))
    
    def validate_summary(self, summary: str) -> bool:
        """
        Validate if summary contains actual news.
        
        Args:
            summary: Summary text to validate
            
        Returns:
            True if summary contains news
        """
        if not summary:
            return False
        
        no_news_indicators = [
            "no recent news",
            "no news found",
            "no premier league news",
            "nothing to report"
        ]
        
        summary_lower = summary.lower()
        return not any(indicator in summary_lower for indicator in no_news_indicators)