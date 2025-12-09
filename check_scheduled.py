#!/usr/bin/env python3
"""
Quick script to check and process scheduled alerts
"""
import os
from dotenv import load_dotenv
from database import Database
from email_service import EmailService, MockEmailService
from scheduler import AlertScheduler

# Load environment variables
load_dotenv()

def main():
    # Initialize database
    db = Database()
    
    # Check scheduled alerts
    scheduled_alerts = db.get_scheduled_alerts()
    all_scheduled = db.get_all_scheduled_alerts()
    
    print(f"Found {len(scheduled_alerts)} alerts ready to be sent")
    print(f"Found {len(all_scheduled)} total scheduled alerts")
    
    if scheduled_alerts:
        print("\nAlerts ready to be sent:")
        for alert in scheduled_alerts:
            print(f"- {alert['poc_name']} ({alert['poc_email']}) - {alert['checklist_title']} - Scheduled for: {alert['scheduled_for']}")
    
    if all_scheduled:
        print("\nAll scheduled alerts:")
        for alert in all_scheduled:
            status = "SENT" if alert['email_sent'] == 1 else "SCHEDULED" if alert['email_status'] == 'SCHEDULED' else "FAILED"
            print(f"- {alert['poc_name']} - {alert['checklist_title']} - {alert['scheduled_for']} - Status: {status}")
    
    # Process scheduled alerts
    if scheduled_alerts:
        print("\nProcessing scheduled alerts...")
        
        # Initialize email service
        use_mock = os.getenv('USE_MOCK_EMAIL', 'true').lower() == 'true'
        
        if use_mock:
            email_service = MockEmailService()
            print("Using Mock Email Service")
        else:
            sender_email = os.getenv('SENDER_EMAIL')
            sender_password = os.getenv('SENDER_PASSWORD')
            smtp_server = os.getenv('SMTP_SERVER', 'smtp.gmail.com')
            smtp_port = int(os.getenv('SMTP_PORT', '587'))
            
            email_service = EmailService(smtp_server, smtp_port, sender_email, sender_password)
            print(f"Using Real Email Service with {sender_email}")
        
        # Initialize scheduler and process alerts
        scheduler = AlertScheduler(db, email_service)
        scheduler.process_scheduled_alerts()
        print("Scheduled alerts processed!")
    else:
        print("\nNo alerts ready to be sent at this time.")

if __name__ == "__main__":
    main()


