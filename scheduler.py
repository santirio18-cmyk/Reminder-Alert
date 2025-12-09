"""
Scheduler for running monthly alert checks
"""
import schedule
import time
from datetime import datetime
from typing import List, Dict
from database import Database
from email_service import EmailService, MockEmailService
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class AlertScheduler:
    def __init__(self, db: Database, email_service: EmailService):
        self.db = db
        self.email_service = email_service
    
    def process_scheduled_alerts(self):
        """
        Process and send all scheduled alerts that are ready
        """
        logger.info(f"Processing scheduled alerts at {datetime.now()}")
        
        try:
            # Get scheduled alerts that are ready to be sent
            scheduled_alerts = self.db.get_scheduled_alerts()
            
            alerts_sent = 0
            alerts_failed = 0
            
            for alert in scheduled_alerts:
                # Double-check that the alert is still unsent (prevent race conditions)
                conn = self.db.get_connection()
                cursor = conn.cursor()
                cursor.execute("SELECT email_sent FROM alert_history WHERE id = ?", (alert['id'],))
                current_status = cursor.fetchone()
                conn.close()
                
                if not current_status or current_status[0] == 1:
                    logger.warning(f"Alert {alert['id']} already processed, skipping")
                    continue
                
                # Get checklist details
                checklist = self.db.get_checklist(alert['checklist_id'])
                if not checklist:
                    logger.error(f"Checklist {alert['checklist_id']} not found")
                    continue
                
                # Generate acknowledgment token
                acknowledgment_token = self.email_service.generate_acknowledgment_token()
                
                # Send alert email with acknowledgment
                success = self.email_service.send_checklist_alert(
                    alert['poc_email'],
                    alert['poc_name'],
                    checklist,
                    acknowledgment_token
                )
                
                # Update the existing alert status instead of creating a new one
                status = "SENT" if success else "FAILED"
                update_success = self.db.update_alert_status(
                    alert['id'],
                    email_sent=success,
                    email_status=status,
                    acknowledgment_token=acknowledgment_token
                )
                
                if not update_success:
                    logger.error(f"Failed to update alert {alert['id']} status")
                
                if success:
                    alerts_sent += 1
                    logger.info(f"Scheduled alert sent to {alert['poc_email']} for checklist: {checklist['title']}")
                else:
                    alerts_failed += 1
                    logger.error(f"Failed to send scheduled alert to {alert['poc_email']}")
            
            if scheduled_alerts:
                logger.info(f"Scheduled alerts processed. Sent: {alerts_sent}, Failed: {alerts_failed}")
            else:
                logger.info("No scheduled alerts ready to be sent")
            
        except Exception as e:
            logger.error(f"Error processing scheduled alerts: {str(e)}")
    
    def process_monthly_alerts(self):
        """
        Process and send all monthly alerts (legacy method for compatibility)
        """
        logger.info(f"Processing monthly alerts at {datetime.now()}")
        # For now, this just processes scheduled alerts
        # You can customize this to send monthly alerts to all assigned POCs
        self.process_scheduled_alerts()
    
    def start_scheduler(self, hour: int = 9, minute: int = 0):
        """
        Start the scheduler to run both monthly and scheduled alerts
        
        Args:
            hour: Hour of day to run monthly alerts (default 9 AM)
            minute: Minute of hour to run monthly alerts (default 0)
        """
        # Schedule for the 1st of every month at specific time
        schedule.every().day.at(f"{hour:02d}:{minute:02d}").do(self.process_monthly_alerts)
        
        # Schedule scheduled alerts check every minute
        schedule.every().minute.do(self.process_scheduled_alerts)
        
        logger.info(f"Scheduler started. Monthly alerts will run daily at {hour}:{minute:02d}")
        logger.info("Scheduled alerts will be checked every minute")
        
        # Run the scheduler
        while True:
            schedule.run_pending()
            time.sleep(60)
    
    def run_now(self):
        """Run the monthly alerts immediately (for testing)"""
        logger.info("Running monthly alerts immediately...")
        self.process_monthly_alerts()
