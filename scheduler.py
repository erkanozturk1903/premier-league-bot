#!/usr/bin/env python3
"""
Scheduler for Premier League News Bot
Runs the bot automatically at specified times.
"""

import schedule
import time
import subprocess
import sys
from datetime import datetime

def run_bot():
    """
    Execute the Premier League bot.
    """
    print(f"\n⏰ Running scheduled task at {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("-" * 50)
    
    try:
        # Run the bot script
        result = subprocess.run(
            [sys.executable, "premier_league_bot.py"],
            capture_output=True,
            text=True
        )
        
        if result.returncode == 0:
            print("✅ Bot executed successfully!")
            print(result.stdout)
        else:
            print("❌ Bot execution failed!")
            print(result.stderr)
    
    except Exception as e:
        print(f"❌ Error running bot: {e}")
    
    print("-" * 50)
    print("⏰ Waiting for next scheduled run...")

def main():
    """
    Main scheduler function.
    """
    print("""
    ╔════════════════════════════════════════════╗
    ║                                            ║
    ║        ⏰ PREMIER LEAGUE BOT SCHEDULER     ║
    ║                                            ║
    ║     Automated Daily News Collection        ║
    ║                                            ║
    ╚════════════════════════════════════════════╝
    """)
    
    # Schedule the bot to run at specific times
    # You can modify these times as needed
    
    # Run every day at 8:00 AM
    schedule.every().day.at("08:00").do(run_bot)
    
    # Optional: Add more schedule times
    # schedule.every().day.at("12:00").do(run_bot)  # Noon
    # schedule.every().day.at("18:00").do(run_bot)  # 6 PM
    
    # For testing: Run every 5 minutes
    # schedule.every(5).minutes.do(run_bot)
    
    # For testing: Run once immediately
    print("\n🚀 Running bot immediately for testing...")
    run_bot()
    
    print("\n⏰ Scheduler is now active!")
    print("📅 Scheduled times:")
    print("   • Every day at 08:00 AM")
    print("\nPress Ctrl+C to stop the scheduler.\n")
    
    # Keep the scheduler running
    while True:
        try:
            schedule.run_pending()
            time.sleep(60)  # Check every minute
        except KeyboardInterrupt:
            print("\n\n👋 Scheduler stopped by user.")
            break
        except Exception as e:
            print(f"❌ Scheduler error: {e}")
            time.sleep(60)

if __name__ == "__main__":
    main()