"""
PDF generation service for Premier League News Bot.
Creates professional PDF reports from news data.
"""

import logging
from datetime import datetime
from typing import List

from reportlab.lib.pagesizes import A4
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.lib import colors

from models import NewsReport, NewsItem
from config import PDFConfig
from exceptions import PDFGenerationError

logger = logging.getLogger(__name__)


class PDFService:
    """
    Service for generating PDF reports.
    """
    
    def __init__(self, config: PDFConfig):
        """
        Initialize PDF service.
        
        Args:
            config: PDF configuration
        """
        self.config = config
        self.styles = self._setup_styles()
        logger.info("PDF service initialized")
    
    def _setup_styles(self) -> dict:
        """
        Set up custom PDF styles.
        
        Returns:
            Dictionary of paragraph styles
        """
        styles = getSampleStyleSheet()
        
        custom_styles = {
            'title': ParagraphStyle(
                'CustomTitle',
                parent=styles['Heading1'],
                fontSize=self.config.title_size,
                textColor=colors.HexColor(self.config.primary_color),
                spaceAfter=30,
                alignment=1  # Center
            ),
            'heading': ParagraphStyle(
                'CustomHeading',
                parent=styles['Heading2'],
                fontSize=self.config.heading_size,
                textColor=colors.HexColor(self.config.secondary_color),
                spaceAfter=12,
                spaceBefore=12
            ),
            'body': ParagraphStyle(
                'CustomBody',
                parent=styles['BodyText'],
                fontSize=self.config.body_size,
                leading=14,
                textColor=colors.HexColor(self.config.text_color)
            )
        }
        
        return custom_styles
    
    def generate_report(self, report: NewsReport) -> str:
        """
        Generate PDF report from news data.
        
        Args:
            report: News report data
            
        Returns:
            Filename of generated PDF
            
        Raises:
            PDFGenerationError: If PDF generation fails
        """
        logger.info("Generating PDF report")
        
        try:
            # Generate filename
            filename = f"premier_league_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf"
            
            # Create document
            doc = SimpleDocTemplate(
                filename,
                pagesize=A4,
                rightMargin=self.config.margin_right,
                leftMargin=self.config.margin_left,
                topMargin=self.config.margin_top,
                bottomMargin=self.config.margin_bottom,
            )
            
            # Build content
            content = self._build_content(report)
            
            # Generate PDF
            doc.build(content)
            
            logger.info(f"PDF report generated: {filename}")
            return filename
            
        except Exception as e:
            logger.error(f"Failed to generate PDF: {e}")
            raise PDFGenerationError(f"Cannot generate PDF: {e}")
    
    def _build_content(self, report: NewsReport) -> List:
        """
        Build PDF content elements.
        
        Args:
            report: News report data
            
        Returns:
            List of report elements
        """
        content = []
        
        # Title
        title = Paragraph(
            "⚽ Premier League Daily Bulletin",
            self.styles['title']
        )
        content.append(title)
        
        # Date
        date = Paragraph(
            f"<b>{report.date}</b>",
            self.styles['body']
        )
        content.append(date)
        content.append(Spacer(1, 20))
        
        # Summary table
        summary = report.get_summary()
        summary_data = [
            ['📊 SUMMARY', ''],
            ['Sites Scanned:', str(summary['total_sources'])],
            ['Successful:', str(summary['successful_sources'])],
            ['Failed:', str(summary['failed_sources'])],
            ['Report Time:', summary['generation_time']]
        ]
        
        summary_table = Table(summary_data, colWidths=[3*inch, 2*inch])
        summary_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor(self.config.primary_color)),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 12),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
            ('GRID', (0, 0), (-1, -1), 1, colors.black)
        ]))
        
        content.append(summary_table)
        content.append(Spacer(1, 30))
        
        # News items
        if report.news_items:
            for item in report.news_items:
                if item.is_valid():
                    # Source heading
                    source_heading = Paragraph(
                        f"{item.source_emoji} {item.source}",
                        self.styles['heading']
                    )
                    content.append(source_heading)
                    
                    # News content
                    news_content = Paragraph(
                        item.content.replace('\n', '<br/>'),
                        self.styles['body']
                    )
                    content.append(news_content)
                    content.append(Spacer(1, 20))
        else:
            no_news = Paragraph(
                "No recent news found today.",
                self.styles['body']
            )
            content.append(no_news)
        
        # Footer
        content.append(Spacer(1, 40))
        footer = Paragraph(
            "<i>This report was automatically generated by AI.</i>",
            self.styles['body']
        )
        content.append(footer)
        
        return content