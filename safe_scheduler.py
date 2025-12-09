#!/usr/bin/env python3
"""
Safe Scheduler Runner - Prevents duplicate alert creation
"""
import os
import sys
import signal
import time
from scheduler import AlertScheduler
from database import Database
from email_service import EmailService
from config import SMTP_SERVER, SMTP_PORT, SENDER_EMAIL, SENDER_PASSWORD
import logging

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class SafeScheduler:
    def __init__(self):
        self.db = Database()
        self.email_service = EmailService(SMTP_SERVER, SMTP_PORT, SENDER_EMAIL, SENDER_PASSWORD)
        self.scheduler = AlertScheduler(self.db, self.email_service)
        self.running = True
        
        # Handle graceful shutdown
        signal.signal(signal.SIGINT, self.signal_handler)
        signal.signal(signal.SIGTERM, self.signal_handler)
    
    def signal_handler(self, signum, frame):
        """Handle shutdown signals gracefully"""
        logger.info(f"Received signal {signum}, shutting down gracefully...")
        self.running = False
    
    def run(self):
        """Run the scheduler safely"""
        logger.info("🚀 Starting Safe Scheduler...")
        logger.info("📧 Using Real Email Service")
        logger.info("🛡️  Duplicate prevention enabled")
        logger.info("⏰ Checking for scheduled alerts every minute")
        logger.info("Press Ctrl+C to stop")
        
        try:
            while self.running:
                # Process scheduled alerts
                self.scheduler.process_scheduled_alerts()
                
                # Wait for 60 seconds or until interrupted
                for _ in range(60):
                    if not self.running:
                        break
                    time.sleep(1)
                    
        except KeyboardInterrupt:
            logger.info("Received keyboard interrupt, shutting down...")
        except Exception as e:
            logger.error(f"Unexpected error: {e}")
        finally:
            logger.info("🛑 Scheduler stopped")

if __name__ == "__main__":
    # Check if another scheduler is already running
    import subprocess
    try:
        result = subprocess.run(['pgrep', '-f', 'safe_scheduler.py'], 
                              capture_output=True, text=True)
        if result.stdout.strip():
            print("❌ Another scheduler is already running!")
            print("Please stop the existing scheduler first.")
            sys.exit(1)
    except FileNotFoundError:
        # pgrep not available, continue
        pass
    
    scheduler = SafeScheduler()
    scheduler.run()


