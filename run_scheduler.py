#!/usr/bin/env python3
"""
Scheduler runner for processing scheduled alerts
"""
import os
import sys
from dotenv import load_dotenv
from database import Database
from email_service import EmailService, MockEmailService
from scheduler import AlertScheduler
import logging

# Load environment variables
load_dotenv()

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

def main():
    """Main scheduler function"""
    try:
        # Initialize database
        db = Database()
        logger.info("Database initialized")
        
        # Initialize email service
        use_mock = os.getenv('USE_MOCK_EMAIL', 'true').lower() == 'true'
        
        if use_mock:
            email_service = MockEmailService()
            logger.info("Using Mock Email Service")
        else:
            sender_email = os.getenv('SENDER_EMAIL')
            sender_password = os.getenv('SENDER_PASSWORD')
            smtp_server = os.getenv('SMTP_SERVER', 'smtp.gmail.com')
            smtp_port = int(os.getenv('SMTP_PORT', '587'))
            
            if not sender_email or not sender_password:
                logger.error("Email credentials not configured. Please check your .env file")
                return
            
            email_service = EmailService(smtp_server, smtp_port, sender_email, sender_password)
            logger.info(f"Using Real Email Service with {sender_email}")
        
        # Initialize scheduler
        scheduler = AlertScheduler(db, email_service)
        
        # Process any pending scheduled alerts immediately
        logger.info("Processing any pending scheduled alerts...")
        scheduler.process_scheduled_alerts()
        
        # Start the scheduler
        logger.info("Starting scheduler...")
        scheduler.start_scheduler()
        
    except KeyboardInterrupt:
        logger.info("Scheduler stopped by user")
    except Exception as e:
        logger.error(f"Scheduler error: {str(e)}")
        sys.exit(1)

if __name__ == "__main__":
    main()


