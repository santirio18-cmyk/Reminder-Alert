"""
Test script to verify email configuration
"""
import os
from dotenv import load_dotenv
from email_service import EmailService, MockEmailService

# Load environment variables
load_dotenv()

print("=== EMAIL CONFIGURATION TEST ===")
print()

# Check environment variables
sender_email = os.getenv('SENDER_EMAIL')
sender_password = os.getenv('SENDER_PASSWORD')
use_mock = os.getenv('USE_MOCK_EMAIL', 'true').lower() == 'true'

print(f"SENDER_EMAIL: {sender_email}")
print(f"SENDER_PASSWORD: {'*' * len(sender_password) if sender_password else 'NOT SET'}")
print(f"USE_MOCK_EMAIL: {use_mock}")
print()

if use_mock:
    print("❌ Still using MOCK email service!")
    print("The system is configured to use mock emails, not real emails.")
    print()
    print("To fix this:")
    print("1. Make sure USE_MOCK_EMAIL=false in .env file")
    print("2. Restart the web application")
else:
    print("✅ Using REAL email service!")
    print(f"Will send emails from: {sender_email}")
    print()
    
    # Test email service
    try:
        email_service = EmailService(
            smtp_server=os.getenv('SMTP_SERVER', 'smtp.gmail.com'),
            smtp_port=int(os.getenv('SMTP_PORT', '587')),
            sender_email=sender_email,
            sender_password=sender_password,
            use_tls=True
        )
        
        # Test sending a simple email
        print("Testing email connection...")
        test_checklist = {
            'title': 'Test Checklist',
            'description': 'This is a test email',
            'items': [
                {'item': 'Test Item 1', 'mandatory': True},
                {'item': 'Test Item 2', 'mandatory': False}
            ]
        }
        
        success = email_service.send_checklist_alert(
            to_email=sender_email,  # Send to self
            poc_name="Test User",
            checklist=test_checklist
        )
        
        if success:
            print("✅ Email sent successfully!")
            print(f"Check your inbox at {sender_email}")
        else:
            print("❌ Email sending failed!")
            
    except Exception as e:
        print(f"❌ Error testing email: {str(e)}")
        print("Check your email credentials and app password.")


