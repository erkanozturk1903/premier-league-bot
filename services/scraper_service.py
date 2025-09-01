"""
Web scraping service for Premier League News Bot.
Handles all web content extraction operations.
"""

import logging
import time
from typing import Optional
import requests
from bs4 import BeautifulSoup

from models import WebsiteContent
from config import ScraperConfig
from exceptions import WebsiteNotAccessibleError, ContentParsingError

logger = logging.getLogger(__name__)


class ScraperService:
    """
    Service for scraping web content.
    """
    
    def __init__(self, config: ScraperConfig):
        """
        Initialize scraper service.
        
        Args:
            config: Scraper configuration
        """
        self.config = config
        self.session = requests.Session()
        self.session.headers.update({
            "User-Agent": config.user_agent
        })
    
    def scrape_website(self, url: str) -> WebsiteContent:
        """
        Scrape content from a website with retry logic.
        
        Args:
            url: URL to scrape
            
        Returns:
            WebsiteContent object with scraped data
            
        Raises:
            WebsiteNotAccessibleError: If website cannot be accessed
            ContentParsingError: If content cannot be parsed
        """
        logger.info(f"Scraping website: {url}")
        
        last_error = None
        
        for attempt in range(self.config.retry_attempts):
            try:
                if attempt > 0:
                    logger.info(f"Retry attempt {attempt + 1}/{self.config.retry_attempts}")
                    time.sleep(self.config.retry_delay)
                
                # Measure response time
                start_time = time.time()
                
                # Make request
                response = self.session.get(
                    url, 
                    timeout=self.config.timeout
                )
                response.raise_for_status()
                
                response_time = time.time() - start_time
                
                # Parse content
                content = self._parse_content(response.content, url)
                content.response_time = response_time
                
                logger.info(f"Successfully scraped {url} in {response_time:.2f}s")
                return content
                
            except requests.RequestException as e:
                last_error = e
                logger.warning(f"Request failed for {url}: {e}")
                continue
            
            except Exception as e:
                last_error = e
                logger.error(f"Unexpected error scraping {url}: {e}")
                continue
        
        # All retries failed
        error_msg = f"Failed after {self.config.retry_attempts} attempts: {last_error}"
        logger.error(f"Scraping failed for {url}: {error_msg}")
        
        raise WebsiteNotAccessibleError(url, str(last_error))
    
    def _parse_content(self, html_content: bytes, url: str) -> WebsiteContent:
        """
        Parse HTML content and extract text.
        
        Args:
            html_content: Raw HTML bytes
            url: Source URL
            
        Returns:
            WebsiteContent with parsed data
            
        Raises:
            ContentParsingError: If parsing fails
        """
        try:
            soup = BeautifulSoup(html_content, 'html.parser')
            
            # Extract title
            title = "No Title"
            if soup.title and soup.title.string:
                title = soup.title.string.strip()
            
            # Remove unwanted elements
            for element in soup(['script', 'style', 'nav', 'header', 'footer', 'aside']):
                element.decompose()
            
            # Extract text
            text = soup.get_text(separator='\n', strip=True)
            
            # Truncate to configured length
            if len(text) > self.config.max_content_length:
                text = text[:self.config.max_content_length]
            
            return WebsiteContent(
                url=url,
                title=title,
                text=text,
                success=True
            )
            
        except Exception as e:
            logger.error(f"Failed to parse content from {url}: {e}")
            raise ContentParsingError(f"Cannot parse content: {e}")
    
    def close(self):
        """Clean up resources."""
        self.session.close()
        logger.info("Scraper service closed")