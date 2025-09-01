"""
Configuration module for Premier League News Bot.
Centralizes all settings and constants.
"""

import os
from typing import List, Dict
from dataclasses import dataclass, field
from dotenv import load_dotenv

# Load environment variables
load_dotenv(override=True)


@dataclass
class NewsSource:
    """Data class for news source configuration."""
    name: str
    url: str
    emoji: str


@dataclass
class EmailConfig:
    """Email configuration settings."""
    smtp_server: str = "smtp.gmail.com"
    smtp_port: int = 587
    sender_email: str = ""
    sender_password: str = ""
    
    def __post_init__(self):
        """Load email credentials from environment."""
        self.sender_email = os.getenv('EMAIL_ADDRESS', '')
        self.sender_password = os.getenv('EMAIL_PASSWORD', '')
    
    def is_configured(self) -> bool:
        """Check if email is properly configured."""
        return bool(self.sender_email and self.sender_password)


@dataclass
class OpenAIConfig:
    """OpenAI API configuration."""
    api_key: str = ""
    model: str = "gpt-4o-mini"
    temperature: float = 0.3
    max_tokens: int = 500
    
    def __post_init__(self):
        """Load API key from environment."""
        self.api_key = os.getenv('OPENAI_API_KEY', '')
    
    def is_configured(self) -> bool:
        """Check if OpenAI is properly configured."""
        return bool(self.api_key)


@dataclass
class ScraperConfig:
    """Web scraper configuration."""
    timeout: int = 10
    max_content_length: int = 3000
    user_agent: str = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/91.0"
    retry_attempts: int = 3
    retry_delay: int = 2  # seconds


@dataclass
class PDFConfig:
    """PDF report configuration."""
    page_size: str = "A4"
    margin_top: int = 72
    margin_bottom: int = 18
    margin_left: int = 72
    margin_right: int = 72
    
    # Colors (Premier League theme)
    primary_color: str = "#38003c"  # Purple
    secondary_color: str = "#00ff87"  # Green
    text_color: str = "#333333"
    
    # Font sizes
    title_size: int = 24
    heading_size: int = 16
    body_size: int = 11


@dataclass
class AppConfig:
    """Main application configuration."""
    
    # News sources to monitor
    news_sources: List[NewsSource] = field(default_factory=lambda: [
        NewsSource(
            name="Sky Sports",
            url="https://www.skysports.com/premier-league-news",
            emoji="🔵"
        ),
        NewsSource(
            name="BBC Sport",
            url="https://www.bbc.com/sport/football/premier-league",
            emoji="🔴"
        ),
        NewsSource(
            name="The Guardian",
            url="https://www.theguardian.com/football/premierleague",
            emoji="📰"
        )
    ])
    
    # Component configurations
    email: EmailConfig = field(default_factory=EmailConfig)
    openai: OpenAIConfig = field(default_factory=OpenAIConfig)
    scraper: ScraperConfig = field(default_factory=ScraperConfig)
    pdf: PDFConfig = field(default_factory=PDFConfig)
    
    # Application settings
    app_name: str = "Premier League News Bot"
    version: str = "2.0"
    log_level: str = "INFO"
    log_file: str = "premier_league_bot.log"
    
    # Teams to focus on (for filtering)
    focus_teams: List[str] = field(default_factory=lambda: [
        "Arsenal", "Liverpool", "Manchester City", 
        "Chelsea", "Tottenham", "Manchester United"
    ])
    
    def validate(self) -> List[str]:
        """
        Validate configuration and return list of errors.
        
        Returns:
            List of error messages (empty if valid)
        """
        errors = []
        
        if not self.openai.is_configured():
            errors.append("OpenAI API key not configured")
        
        if not self.email.is_configured():
            errors.append("Email credentials not configured")
        
        if not self.news_sources:
            errors.append("No news sources configured")
        
        return errors
    
    def get_status(self) -> Dict[str, bool]:
        """
        Get configuration status.
        
        Returns:
            Dictionary with component status
        """
        return {
            "openai": self.openai.is_configured(),
            "email": self.email.is_configured(),
            "news_sources": len(self.news_sources) > 0
        }


# Global configuration instance
config = AppConfig()