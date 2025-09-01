"""
Data models for Premier League News Bot.
Defines structured data types used throughout the application.
"""

from dataclasses import dataclass, field
from datetime import datetime
from typing import List, Optional
from enum import Enum


class NewsStatus(Enum):
    """Status of news collection from a source."""
    SUCCESS = "success"
    FAILED = "failed"
    NO_NEWS = "no_news"
    PENDING = "pending"


@dataclass
class NewsItem:
    """
    Represents a single news item from a source.
    """
    source: str
    source_emoji: str
    content: str
    collected_at: datetime = field(default_factory=datetime.now)
    status: NewsStatus = NewsStatus.SUCCESS
    error_message: Optional[str] = None
    
    def is_valid(self) -> bool:
        """Check if news item contains valid content."""
        return (
            self.status == NewsStatus.SUCCESS and 
            self.content and 
            "no recent news" not in self.content.lower()
        )


@dataclass
class NewsReport:
    """
    Represents a complete news report ready for distribution.
    """
    title: str
    date: str
    news_items: List[NewsItem]
    total_sources: int
    successful_sources: int
    generation_time: datetime = field(default_factory=datetime.now)
    pdf_filename: Optional[str] = None
    
    def __post_init__(self):
        """Calculate statistics after initialization."""
        self.successful_sources = len([
            item for item in self.news_items 
            if item.status == NewsStatus.SUCCESS
        ])
    
    def get_summary(self) -> dict:
        """
        Get report summary statistics.
        
        Returns:
            Dictionary with summary information
        """
        return {
            "date": self.date,
            "total_sources": self.total_sources,
            "successful_sources": self.successful_sources,
            "failed_sources": self.total_sources - self.successful_sources,
            "generation_time": self.generation_time.strftime("%H:%M"),
            "has_news": len(self.news_items) > 0
        }


@dataclass
class EmailRequest:
    """
    Represents an email sending request.
    """
    recipient: str
    subject: str
    body: str
    attachment_path: Optional[str] = None
    sender_email: Optional[str] = None
    
    def validate_email(self) -> bool:
        """
        Basic email validation.
        
        Returns:
            True if email appears valid
        """
        import re
        pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        return bool(re.match(pattern, self.recipient))


@dataclass
class WebsiteContent:
    """
    Represents scraped content from a website.
    """
    url: str
    title: str
    text: str
    scraped_at: datetime = field(default_factory=datetime.now)
    success: bool = True
    error_message: Optional[str] = None
    response_time: Optional[float] = None  # in seconds
    
    def get_word_count(self) -> int:
        """Get word count of scraped text."""
        return len(self.text.split()) if self.text else 0
    
    def get_truncated_text(self, max_chars: int = 3000) -> str:
        """
        Get truncated version of text.
        
        Args:
            max_chars: Maximum number of characters
            
        Returns:
            Truncated text
        """
        if len(self.text) <= max_chars:
            return self.text
        return self.text[:max_chars] + "..."


@dataclass
class GPTSummaryRequest:
    """
    Request for GPT summarization.
    """
    source_name: str
    content: str
    focus_teams: List[str] = field(default_factory=list)
    max_items: int = 5
    
    def get_system_prompt(self) -> str:
        """
        Generate system prompt for GPT.
        
        Returns:
            System prompt string
        """
        teams_list = ", ".join(self.focus_teams) if self.focus_teams else "all teams"
        
        return f"""You are a Premier League editor.
        
        Your task:
        1. Find ONLY Premier League related news in the given text
        2. Summarize the top {self.max_items} most important news items
        3. Each summary should be 1-2 sentences
        
        Focus on:
        - {teams_list}
        - Transfer news
        - Match results
        - Injuries
        - Manager statements
        
        Format:
        • News 1: [Summary]
        • News 2: [Summary]
        
        Write in English. If no news found, say "No recent news"."""


@dataclass
class BotExecutionResult:
    """
    Result of bot execution.
    """
    success: bool
    report: Optional[NewsReport] = None
    email_sent: bool = False
    errors: List[str] = field(default_factory=list)
    execution_time: Optional[float] = None  # in seconds
    
    def add_error(self, error: str):
        """Add an error message."""
        self.errors.append(error)
        self.success = False
    
    def get_summary_message(self) -> str:
        """
        Get human-readable summary message.
        
        Returns:
            Summary message string
        """
        if self.success:
            msg = "✅ Bot execution completed successfully!"
            if self.report:
                msg += f"\n   • Collected news from {self.report.successful_sources} sources"
            if self.email_sent:
                msg += "\n   • Email sent successfully"
            if self.execution_time:
                msg += f"\n   • Execution time: {self.execution_time:.2f} seconds"
        else:
            msg = "❌ Bot execution failed!"
            for error in self.errors:
                msg += f"\n   • {error}"
        
        return msg