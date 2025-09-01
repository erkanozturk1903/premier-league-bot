# ⚽ Premier League News Bot v2.0 - Professional Edition

A production-ready, automated bot that intelligently collects Premier League news from multiple sources, summarizes them using AI, creates professional PDF reports, and distributes them via email. Built with enterprise-grade architecture and comprehensive error handling.

## 🌟 Features

### Core Functionality
- 🌐 **Intelligent Web Scraping**: Robust scraping with retry logic and error handling
- 🤖 **AI-Powered Summarization**: Advanced GPT-4 integration with custom prompts
- 📄 **Professional PDF Reports**: Branded reports with tables, styling, and metadata
- 📧 **Reliable Email Delivery**: Comprehensive email service with validation
- ⏰ **Automated Scheduling**: Flexible scheduling with monitoring capabilities

### Professional Features
- 🏗️ **Modular Architecture**: Clean separation of concerns with service pattern
- 🔧 **Configuration Management**: Centralized, validated configuration system
- 📊 **Comprehensive Logging**: Structured logging with multiple output options
- 🛡️ **Error Handling**: Custom exceptions with graceful degradation
- ✅ **Input Validation**: Robust validation for all user inputs
- 🔄 **Retry Mechanisms**: Automatic retry with exponential backoff
- 📈 **Execution Monitoring**: Detailed execution metrics and reporting

## 📦 Installation

### 1. Clone and Setup

```bash
git clone <your-repo-url>
cd web_scraping_project

# Create virtual environment (recommended)
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

### 3. Set up environment variables

Create a `.env` file in the project root with your credentials:

```env
# OpenAI API Configuration
OPENAI_API_KEY=sk-proj-your-openai-api-key-here

# Email Configuration (Gmail)
EMAIL_ADDRESS=your-email@gmail.com
EMAIL_PASSWORD=your-app-password-here
```

#### Getting your credentials:

**OpenAI API Key:**
1. Go to [platform.openai.com](https://platform.openai.com)
2. Sign in or create an account
3. Navigate to API Keys section
4. Create a new API key

**Gmail App Password:**
1. Enable 2-Factor Authentication on your Google account
2. Go to [myaccount.google.com/apppasswords](https://myaccount.google.com/apppasswords)
3. Generate an app-specific password
4. Use this password instead of your regular Gmail password

## 🚀 Usage

### Run manually

```bash
python premier_league_bot.py
```

The bot will:
1. Scrape news from configured sources
2. Summarize using GPT-4
3. Create a PDF report
4. Send it to the specified email address

### Run with scheduler

To run the bot automatically at scheduled times:

```bash
python scheduler.py
```

By default, it runs daily at 8:00 AM. You can modify the schedule in `scheduler.py`.

## 📁 Project Structure

```
web_scraping_project/
│
├── premier_league_bot.py    # Main orchestrator
├── config.py               # Centralized configuration
├── models.py               # Data models and structures
├── exceptions.py           # Custom exception classes
├── utils.py                # Utility functions and logging
│
├── services/               # Business logic services
│   ├── __init__.py
│   ├── scraper_service.py  # Web scraping logic
│   ├── ai_service.py       # OpenAI integration
│   ├── pdf_service.py      # PDF generation
│   └── email_service.py    # Email handling
│
├── scheduler.py            # Automated scheduling
├── requirements.txt        # Dependencies with versions
├── .env                   # Environment variables
├── README.md              # Documentation
└── premier_league_*.pdf    # Generated reports
```

## 🎯 How It Works

### Architecture Overview

1. **Configuration Layer**: Validates and manages all settings
2. **Service Layer**: Modular services handle specific responsibilities
3. **Model Layer**: Structured data types with validation
4. **Orchestration Layer**: Main bot coordinates all operations

### Execution Flow

1. **Initialization**: Load configuration, validate settings, initialize services
2. **News Collection**: Parallel scraping with retry logic and error handling
3. **AI Processing**: Intelligent summarization with custom prompts per source
4. **Report Generation**: Professional PDF creation with dynamic content
5. **Distribution**: Validated email delivery with attachment handling
6. **Monitoring**: Comprehensive logging and execution metrics

## 🛠️ Customization

### Add more news sources

Edit the `news_sites` list in `PremierLeagueBot.__init__()`:

```python
self.news_sites = [
    {
        "name": "Your News Site",
        "url": "https://example.com/football",
        "emoji": "📰"
    },
    # Add more sites here
]
```

### Change the schedule

Modify `scheduler.py`:

```python
# Run at different times
schedule.every().day.at("08:00").do(run_bot)
schedule.every().day.at("18:00").do(run_bot)

# Or run every few hours
schedule.every(4).hours.do(run_bot)
```

### Filter specific teams

Modify the GPT-4 prompt in `get_news_from_site()` to focus on specific teams.

## 🐛 Troubleshooting

### Configuration Issues

**"Configuration errors detected"**
- Run the bot to see detailed configuration status
- Check your `.env` file format and values
- Ensure all required environment variables are set

**"OpenAI API key not configured"**
- Verify `OPENAI_API_KEY` in `.env` file
- Check API key format starts with `sk-proj-`
- Ensure you have sufficient OpenAI credits

### Email Issues

**"Email credentials not configured"**
- Set `EMAIL_ADDRESS` and `EMAIL_PASSWORD` in `.env`
- Use App Password for Gmail, not regular password
- Enable 2-Factor Authentication first

### Scraping Issues

**"Website not accessible"**
- Check internet connection
- Some sites may have rate limiting
- The bot includes automatic retry logic

### PDF Issues

**"PDF generation failed"**
- Ensure write permissions in working directory
- Check ReportLab installation: `pip install reportlab>=4.0.0`

### Performance Issues

**Slow execution**
- Enable DEBUG logging to identify bottlenecks
- Check network connectivity
- OpenAI API calls may have latency

### Getting Help

1. **Check Logs**: Enable detailed logging in configuration
2. **Configuration Status**: Run bot to see component status
3. **Validate Setup**: Ensure all requirements are met
4. **Test Components**: Run individual services for isolated testing

## 📝 Requirements

### System Requirements
- Python 3.8+ (recommended 3.9+)
- 512MB+ RAM for processing
- Internet connection with stable connectivity
- Write permissions for PDF generation and logging

### External Dependencies
- OpenAI API account with available credits
- Email provider with SMTP access (Gmail recommended)
- App Password configured for email provider

### Development Requirements (Optional)
- Git for version control
- Virtual environment (venv/conda)
- IDE with Python support
- mypy for type checking
- pytest for testing

## 🤝 Contributing

### Development Setup
```bash
# Clone repository
git clone <repo-url>
cd web_scraping_project

# Setup development environment
python -m venv dev-env
source dev-env/bin/activate
pip install -r requirements.txt

# Install development tools
pip install mypy black flake8 pytest

# Run type checking
mypy .

# Format code
black .

# Lint code
flake8 .

# Run tests
pytest
```

### Contributing Guidelines
1. Fork the repository
2. Create a feature branch
3. Write tests for new functionality
4. Ensure all tests pass
5. Format code with black
6. Submit a pull request

### Areas for Contribution
- Additional news sources
- Enhanced PDF templates
- Testing framework expansion
- Performance optimizations
- Documentation improvements

## 📄 License

MIT License - feel free to use this project for your own purposes.

## 🙏 Acknowledgments

- OpenAI for GPT-4 API
- ReportLab for PDF generation
- BeautifulSoup for web scraping
- Premier League news sources

## 📧 Contact

For questions or support, please open an issue on GitHub.

## 🚀 Production Deployment

### Docker Support (Future)
```bash
# Build container
docker build -t premier-league-bot .

# Run with environment
docker run --env-file .env premier-league-bot
```

### Cloud Deployment Options
- **AWS Lambda**: Serverless scheduled execution
- **Google Cloud Functions**: Event-driven processing
- **Heroku Scheduler**: Simple scheduled tasks
- **GitHub Actions**: CI/CD integrated scheduling

---

## 📄 License and Legal

### License
MIT License - see LICENSE file for details.

### Responsible Usage
- **Educational Purpose**: This bot is designed for learning and demonstration
- **Rate Limiting**: Respects website rate limits and robots.txt
- **API Usage**: Use OpenAI API within their terms of service
- **Data Privacy**: No personal data is stored or transmitted beyond email delivery
- **Website Terms**: Please respect the terms of service of scraped websites

### Disclaimer
This software is provided "as is" without warranties. Users are responsible for complying with all applicable laws and terms of service.