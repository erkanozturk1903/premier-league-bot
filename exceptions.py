"""
Custom exceptions for Premier League News Bot.
Provides specific error types for better error handling.
"""


class PremierLeagueBotError(Exception):
    """Base exception for all bot-related errors."""
    pass


class ConfigurationError(PremierLeagueBotError):
    """Raised when configuration is invalid or missing."""
    pass


class ScraperError(PremierLeagueBotError):
    """Base exception for web scraping errors."""
    pass


class WebsiteNotAccessibleError(ScraperError):
    """Raised when a website cannot be accessed."""
    def __init__(self, url: str, reason: str = None):
        self.url = url
        self.reason = reason
        message = f"Cannot access website: {url}"
        if reason:
            message += f" - {reason}"
        super().__init__(message)


class ContentParsingError(ScraperError):
    """Raised when content cannot be parsed properly."""
    pass


class OpenAIError(PremierLeagueBotError):
    """Base exception for OpenAI API errors."""
    pass


class APIKeyError(OpenAIError):
    """Raised when API key is invalid or missing."""
    pass


class SummarizationError(OpenAIError):
    """Raised when content summarization fails."""
    def __init__(self, source: str, reason: str = None):
        self.source = source
        self.reason = reason
        message = f"Failed to summarize content from {source}"
        if reason:
            message += f": {reason}"
        super().__init__(message)


class PDFGenerationError(PremierLeagueBotError):
    """Raised when PDF report generation fails."""
    pass


class EmailError(PremierLeagueBotError):
    """Base exception for email-related errors."""
    pass


class EmailConfigurationError(EmailError):
    """Raised when email is not properly configured."""
    pass


class EmailSendError(EmailError):
    """Raised when email cannot be sent."""
    def __init__(self, recipient: str, reason: str = None):
        self.recipient = recipient
        self.reason = reason
        message = f"Failed to send email to {recipient}"
        if reason:
            message += f": {reason}"
        super().__init__(message)


class ValidationError(PremierLeagueBotError):
    """Raised when input validation fails."""
    def __init__(self, field: str, value: any, reason: str):
        self.field = field
        self.value = value
        self.reason = reason
        message = f"Validation failed for {field}: {reason}"
        super().__init__(message)