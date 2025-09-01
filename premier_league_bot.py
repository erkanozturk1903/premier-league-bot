#!/usr/bin/env python3
"""
Premier League News Bot - Improved Architecture
A professional bot that collects, summarizes, and distributes Premier League news.
"""

import logging
import time
from datetime import datetime
from typing import List, Optional

# Import configuration and utilities
from config import config
from models import (
    NewsItem, NewsReport, EmailRequest, 
    GPTSummaryRequest, BotExecutionResult, NewsStatus
)
from exceptions import (
    PremierLeagueBotError, ConfigurationError,
    WebsiteNotAccessibleError, SummarizationError
)
from utils import setup_logging, validate_email, get_formatted_date, format_execution_time

# Import services
from services import (
    ScraperService,
    AIService,
    PDFService,
    EmailService
)

# Set up logging
logger = setup_logging(config.log_level, config.log_file)


# === MAIN BOT ORCHESTRATOR ===

class PremierLeagueBot:
    """
    Main orchestrator for the Premier League News Bot.
    Coordinates between different services to collect, process, and distribute news.
    """
    
    def __init__(self):
        """
        Initialize the bot with dependency injection.
        
        Raises:
            ConfigurationError: If configuration is invalid
        """
        logger.info("Initializing Premier League Bot")
        
        # Validate configuration
        errors = config.validate()
        if errors:
            error_msg = "Configuration errors: " + "; ".join(errors)
            logger.error(error_msg)
            raise ConfigurationError(error_msg)
        
        # Initialize services
        self.scraper = ScraperService(config.scraper)
        self.ai_service = AIService(config.openai)
        self.pdf_service = PDFService(config.pdf)
        self.email_service = EmailService(config.email)
        
        # Initialize state
        self.today = get_formatted_date()
        self.news_items: List[NewsItem] = []
        
        logger.info(f"Bot initialized successfully for {self.today}")
        print(f"🤖 Premier League Bot initialized!")
        print(f"📅 Date: {self.today}")
    
    def _process_news_source(self, source) -> NewsItem:
        """
        Process a single news source: scrape and summarize.
        
        Args:
            source: News source configuration
            
        Returns:
            NewsItem with results
        """
        print(f"\n{source.emoji} Processing {source.name}...")
        logger.info(f"Processing news source: {source.name}")
        
        # Create news item
        news_item = NewsItem(
            source=source.name,
            source_emoji=source.emoji,
            content="",
            status=NewsStatus.PENDING
        )
        
        try:
            # 1. Scrape website
            print(f"   📥 Scraping {source.name}...")
            website_content = self.scraper.scrape_website(source.url)
            
            if not website_content.success:
                raise WebsiteNotAccessibleError(source.url, "Scraping failed")
            
            # 2. Summarize with AI
            print("   🤖 Summarizing with AI...")
            summary_request = GPTSummaryRequest(
                source_name=source.name,
                content=website_content.text,
                focus_teams=config.focus_teams
            )
            
            summary = self.ai_service.summarize_news(summary_request)
            
            # 3. Validate summary
            if self.ai_service.validate_summary(summary):
                news_item.content = summary
                news_item.status = NewsStatus.SUCCESS
                print("   ✅ News collected successfully!")
            else:
                news_item.status = NewsStatus.NO_NEWS
                print("   ℹ️ No recent news found")
            
        except WebsiteNotAccessibleError as e:
            logger.warning(f"Cannot access {source.name}: {e}")
            news_item.status = NewsStatus.FAILED
            news_item.error_message = str(e)
            print(f"   ⚠️ Website not accessible: {e.reason}")
            
        except SummarizationError as e:
            logger.error(f"Summarization failed for {source.name}: {e}")
            news_item.status = NewsStatus.FAILED
            news_item.error_message = str(e)
            print(f"   ❌ Summarization failed: {e.reason}")
            
        except Exception as e:
            logger.error(f"Unexpected error processing {source.name}: {e}")
            news_item.status = NewsStatus.FAILED
            news_item.error_message = str(e)
            print(f"   ❌ Unexpected error: {e}")
        
        return news_item
    
    def collect_all_news(self) -> List[NewsItem]:
        """
        Collect news from all configured sources.
        
        Returns:
            List of NewsItem objects
        """
        print("\n" + "="*50)
        print("📰 COLLECTING NEWS...")
        print("="*50)
        
        self.news_items = []
        
        for source in config.news_sources:
            news_item = self._process_news_source(source)
            self.news_items.append(news_item)
        
        # Count successful collections
        successful = len([item for item in self.news_items if item.is_valid()])
        
        print(f"\n✅ Collected news from {successful}/{len(config.news_sources)} sources!")
        logger.info(f"News collection complete: {successful} successful sources")
        
        return self.news_items
    
    def create_pdf_report(self) -> Optional[str]:
        """
        Create PDF report from collected news.
        
        Returns:
            Filename of created PDF or None if failed
        """
        print("\n📄 Creating PDF report...")
        
        try:
            # Create news report
            report = NewsReport(
                title="Premier League Daily Bulletin",
                date=self.today,
                news_items=self.news_items,
                total_sources=len(config.news_sources),
                successful_sources=0  # Will be calculated in __post_init__
            )
            
            # Generate PDF
            filename = self.pdf_service.generate_report(report)
            print(f"✅ PDF created: {filename}")
            
            return filename
            
        except Exception as e:
            logger.error(f"Failed to create PDF: {e}")
            print(f"❌ PDF creation failed: {e}")
            return None
    
    def send_email_report(self, pdf_filename: str, recipient_email: str) -> bool:
        """
        Send PDF report via email.
        
        Args:
            pdf_filename: Path to PDF file
            recipient_email: Recipient's email address
            
        Returns:
            True if successful
        """
        print(f"\n📧 Sending email to: {recipient_email}")
        
        # Validate email
        if not validate_email(recipient_email):
            print("❌ Invalid email address format!")
            return False
        
        try:
            # Count successful news sources
            successful = len([item for item in self.news_items if item.is_valid()])
            
            # Create email request
            email_request = EmailRequest(
                recipient=recipient_email,
                subject=f"⚽ Premier League News - {datetime.now().strftime('%d.%m.%Y')}",
                body=f"""
Hello!

Your daily Premier League news report is attached.

📊 Summary:
• {len(config.news_sources)} sites scanned
• {successful} sources with news collected

Enjoy reading!

⚽ Premier League Bot
{config.app_name} v{config.version}
""",
                attachment_path=pdf_filename
            )
            
            # Send email
            self.email_service.send_email(email_request)
            print("✅ Email sent successfully!")
            return True
            
        except Exception as e:
            logger.error(f"Failed to send email: {e}")
            print(f"❌ Email failed: {e}")
            return False
    
    def run(self, recipient_email: str) -> BotExecutionResult:
        """
        Execute all bot operations.
        
        Args:
            recipient_email: Email address for report delivery
            
        Returns:
            BotExecutionResult with execution details
        """
        print("\n" + "="*60)
        print("⚽ PREMIER LEAGUE NEWS BOT STARTING")
        print("="*60)
        
        start_time = time.time()
        result = BotExecutionResult(success=True)
        
        try:
            # 1. Collect news
            self.collect_all_news()
            
            # Check if we have any valid news
            valid_news = [item for item in self.news_items if item.is_valid()]
            if not valid_news:
                logger.warning("No valid news collected from any source")
                print("⚠️ No news found from any source")
            
            # 2. Create PDF report
            pdf_file = self.create_pdf_report()
            if not pdf_file:
                result.add_error("Failed to create PDF report")
                return result
            
            # 3. Send email
            email_sent = self.send_email_report(pdf_file, recipient_email)
            result.email_sent = email_sent
            
            if not email_sent:
                result.add_error("Failed to send email")
            
            # Set execution time
            result.execution_time = time.time() - start_time
            
            # Create report for result
            result.report = NewsReport(
                title="Premier League Daily Bulletin",
                date=self.today,
                news_items=self.news_items,
                total_sources=len(config.news_sources),
                successful_sources=0,
                pdf_filename=pdf_file
            )
            
        except Exception as e:
            logger.error(f"Bot execution failed: {e}")
            result.add_error(f"Unexpected error: {e}")
        
        finally:
            # Clean up
            self.cleanup()
        
        # Print summary
        print("\n" + "="*60)
        print(result.get_summary_message())
        print("="*60)
        
        return result
    
    def cleanup(self):
        """Clean up resources."""
        try:
            self.scraper.close()
            logger.info("Cleanup completed")
        except Exception as e:
            logger.error(f"Cleanup error: {e}")

# === MAIN PROGRAM ===

def main():
    """
    Main entry point of the program.
    """
    
    print(f"""
    ╔════════════════════════════════════════════╗
    ║                                            ║
    ║     ⚽ PREMIER LEAGUE NEWS BOT ⚽          ║
    ║                                            ║
    ║     PDF Report with Email System           ║
    ║         v{config.version} - Professional Edition      ║
    ║                                            ║
    ╚════════════════════════════════════════════╝
    """)
    
    # Show configuration status
    print("\n📊 Configuration Status:")
    status = config.get_status()
    for component, configured in status.items():
        icon = "✅" if configured else "❌"
        print(f"   {icon} {component.replace('_', ' ').title()}: {'Ready' if configured else 'Not configured'}")
    
    # Validate configuration
    errors = config.validate()
    if errors:
        print("\n❌ Configuration errors detected:")
        for error in errors:
            print(f"   • {error}")
        print("\n💡 Please check your .env file and try again.")
        return
    
    # Get email address from user
    print("\n" + "="*50)
    recipient = input("📧 Enter recipient email address: ").strip()
    
    # Validate email
    while recipient and not validate_email(recipient):
        print("   ❌ Invalid email format!")
        recipient = input("📧 Please enter a valid email address: ").strip()
    
    if not recipient:
        # Use default from config
        recipient = config.email.sender_email
        print(f"   Using default: {recipient}")
    
    try:
        # Initialize and run bot
        print("\n🚀 Starting bot...")
        bot = PremierLeagueBot()
        result = bot.run(recipient)
        
        # Show execution time
        if result.execution_time:
            print(f"\n⏱️ Total execution time: {format_execution_time(result.execution_time)}")
        
    except ConfigurationError as e:
        logger.error(f"Configuration error: {e}")
        print(f"\n❌ Configuration Error: {e}")
        print("💡 Please check your .env file and configuration.")
    
    except PremierLeagueBotError as e:
        logger.error(f"Bot error: {e}")
        print(f"\n❌ Bot Error: {e}")
    
    except KeyboardInterrupt:
        print("\n\n⚠️ Bot stopped by user.")
        logger.info("Bot stopped by user")
    
    except Exception as e:
        logger.error(f"Unexpected error: {e}", exc_info=True)
        print(f"\n❌ Unexpected Error: {e}")
        print("Please check the log file for details.")
    
    print("\n👋 Thank you for using Premier League News Bot!")

# Run the program
if __name__ == "__main__":
    main()