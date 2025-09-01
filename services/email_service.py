"""
Email service for Premier League News Bot.
Handles email composition and sending.
"""

import logging
import smtplib
from pathlib import Path
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from email.mime.base import MIMEBase
from email import encoders

from models import EmailRequest
from config import EmailConfig
from exceptions import EmailConfigurationError, EmailSendError

logger = logging.getLogger(__name__)


class EmailService:
    """
    Service for sending emails with attachments.
    """
    
    def __init__(self, config: EmailConfig):
        """
        Initialize email service.
        
        Args:
            config: Email configuration
            
        Raises:
            EmailConfigurationError: If email is not configured
        """
        if not config.is_configured():
            raise EmailConfigurationError(
                "Email credentials not configured. "
                "Please set EMAIL_ADDRESS and EMAIL_PASSWORD in .env file"
            )
        
        self.config = config
        logger.info("Email service initialized")
    
    def send_email(self, request: EmailRequest) -> bool:
        """
        Send email with optional attachment.
        
        Args:
            request: Email request with recipient and content
            
        Returns:
            True if email sent successfully
            
        Raises:
            EmailSendError: If email cannot be sent
        """
        logger.info(f"Sending email to {request.recipient}")
        
        # Validate email address
        if not request.validate_email():
            raise EmailSendError(
                request.recipient, 
                "Invalid email address format"
            )
        
        try:
            # Create message
            msg = self._create_message(request)
            
            # Add attachment if provided
            if request.attachment_path:
                self._add_attachment(msg, request.attachment_path)
            
            # Send email
            self._send_via_smtp(msg, request.recipient)
            
            logger.info(f"Email sent successfully to {request.recipient}")
            return True
            
        except Exception as e:
            logger.error(f"Failed to send email to {request.recipient}: {e}")
            raise EmailSendError(request.recipient, str(e))
    
    def _create_message(self, request: EmailRequest) -> MIMEMultipart:
        """
        Create email message.
        
        Args:
            request: Email request
            
        Returns:
            Configured MIME message
        """
        msg = MIMEMultipart()
        msg['From'] = request.sender_email or self.config.sender_email
        msg['To'] = request.recipient
        msg['Subject'] = request.subject
        
        msg.attach(MIMEText(request.body, 'plain'))
        
        return msg
    
    def _add_attachment(self, msg: MIMEMultipart, file_path: str):
        """
        Add file attachment to email.
        
        Args:
            msg: Email message
            file_path: Path to attachment file
            
        Raises:
            FileNotFoundError: If attachment file doesn't exist
        """
        path = Path(file_path)
        
        if not path.exists():
            raise FileNotFoundError(f"Attachment not found: {file_path}")
        
        logger.info(f"Attaching file: {file_path}")
        
        with open(file_path, "rb") as attachment:
            part = MIMEBase('application', 'octet-stream')
            part.set_payload(attachment.read())
            encoders.encode_base64(part)
            part.add_header(
                'Content-Disposition',
                f'attachment; filename= {path.name}'
            )
            msg.attach(part)
    
    def _send_via_smtp(self, msg: MIMEMultipart, recipient: str):
        """
        Send message via SMTP.
        
        Args:
            msg: Email message
            recipient: Recipient email address
            
        Raises:
            Exception: If SMTP operation fails
        """
        with smtplib.SMTP(self.config.smtp_server, self.config.smtp_port) as server:
            server.starttls()
            server.login(self.config.sender_email, self.config.sender_password)
            
            text = msg.as_string()
            server.sendmail(
                self.config.sender_email,
                recipient,
                text
            )
            
            logger.info("Email sent via SMTP successfully")