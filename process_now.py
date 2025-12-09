#!/usr/bin/env python3
"""
Manual script to process scheduled alerts immediately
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
    
    # Initialize scheduler
    scheduler = AlertScheduler(db, email_service)
    
    # Process scheduled alerts
    print("Processing scheduled alerts...")
    scheduler.process_scheduled_alerts()
    
    # Check results
    scheduled_alerts = db.get_scheduled_alerts()
    all_scheduled = db.get_all_scheduled_alerts()
    
    print(f"\nAfter processing:")
    print(f"Alerts ready to be sent: {len(scheduled_alerts)}")
    print(f"Total scheduled alerts: {len(all_scheduled)}")
    
    print("\nUpdated status:")
    for alert in all_scheduled:
        status = "SENT" if alert['email_sent'] == 1 else "SCHEDULED" if alert['email_status'] == 'SCHEDULED' else "FAILED"
        print(f"- {alert['poc_name']} - {alert['checklist_title']} - {alert['scheduled_for']} - Status: {status}")

if __name__ == "__main__":
    main()


