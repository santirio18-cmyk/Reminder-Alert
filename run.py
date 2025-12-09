"""
Main entry point for running the Alerts System
"""
import os
import logging
from database import Database
from email_service import MockEmailService, EmailService
from scheduler import AlertScheduler
import schedule
import time

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


def main():
    """Main function to start the alerts system"""
    logger.info("Starting Alerts System...")
    
    # Initialize database
    db = Database()
    logger.info("Database initialized")
    
    # Initialize email service
    if os.getenv('USE_MOCK_EMAIL', 'true').lower() == 'true':
        email_service = MockEmailService()
        logger.info("Using Mock Email Service (no actual emails will be sent)")
    else:
        email_service = EmailService(
            smtp_server=os.getenv('SMTP_SERVER', 'smtp.gmail.com'),
            smtp_port=int(os.getenv('SMTP_PORT', '587')),
            sender_email=os.getenv('SENDER_EMAIL', ''),
            sender_password=os.getenv('SENDER_PASSWORD', ''),
            use_tls=True
        )
        logger.info("Using Real Email Service")
    
    # Initialize scheduler
    scheduler = AlertScheduler(db, email_service)
    
    # Run immediately for testing (optional)
    run_now = os.getenv('RUN_IMMEDIATELY', 'false').lower() == 'true'
    if run_now:
        logger.info("Running alerts immediately...")
        scheduler.run_now()
    
    # Schedule monthly alerts
    hour = int(os.getenv('SCHEDULER_HOUR', '9'))
    minute = int(os.getenv('SCHEDULER_MINUTE', '0'))
    
    schedule.every().day.at(f"{hour:02d}:{minute:02d}").do(lambda: scheduler.run_now() if run_once_per_month() else None)
    
    logger.info(f"Scheduler started. Alerts will run at {hour:02d}:{minute:02d} daily")
    logger.info("Note: For true monthly scheduling, use cron or a task scheduler")
    
    try:
        while True:
            schedule.run_pending()
            time.sleep(60)
    except KeyboardInterrupt:
        logger.info("Shutting down scheduler...")


def run_once_per_month():
    """Check if alerts should run today (first day of month)"""
    from datetime import datetime
    return datetime.now().day == 1


if __name__ == "__main__":
    main()


