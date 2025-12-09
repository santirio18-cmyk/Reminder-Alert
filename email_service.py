"""
Email service for sending alert emails to POCs
"""
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from typing import List, Dict, Optional
from datetime import datetime
import logging
import uuid

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class EmailService:
    def __init__(self, smtp_server: str, smtp_port: int, sender_email: str, 
                 sender_password: str, use_tls: bool = True):
        self.smtp_server = smtp_server
        self.smtp_port = smtp_port
        self.sender_email = sender_email
        self.sender_password = sender_password
        self.use_tls = use_tls
    
    def generate_acknowledgment_token(self) -> str:
        """Generate unique acknowledgment token"""
        return str(uuid.uuid4())
    
    def send_checklist_alert(self, to_email: str, poc_name: str, checklist: Dict, acknowledgment_token: str = None) -> bool:
        """
        Send a checklist alert email to a POC with acknowledgment button
        
        Args:
            to_email: Recipient email address
            poc_name: Name of the POC
            checklist: Checklist dictionary with items
            acknowledgment_token: Unique token for acknowledgment tracking
            
        Returns:
            bool: True if email sent successfully, False otherwise
        """
        try:
            # Create email message
            msg = MIMEMultipart('alternative')
            msg['Subject'] = f"Monthly Checklist Alert: {checklist['title']}"
            msg['From'] = self.sender_email
            msg['To'] = to_email
            
            # Create email content
            text_content = self._create_text_email(poc_name, checklist, acknowledgment_token)
            html_content = self._create_html_email(poc_name, checklist, acknowledgment_token)
            
            # Add both plain text and HTML versions
            text_part = MIMEText(text_content, 'plain')
            html_part = MIMEText(html_content, 'html')
            
            msg.attach(text_part)
            msg.attach(html_part)
            
            # Send email
            with smtplib.SMTP(self.smtp_server, self.smtp_port) as server:
                if self.use_tls:
                    server.starttls()
                server.login(self.sender_email, self.sender_password)
                server.send_message(msg)
            
            logger.info(f"Email sent successfully to {to_email} for checklist: {checklist['title']}")
            return True
            
        except Exception as e:
            logger.error(f"Failed to send email to {to_email}: {str(e)}")
            return False
    
    def _create_text_email(self, poc_name: str, checklist: Dict, acknowledgment_token: str = None) -> str:
        """Create plain text version of email"""
        items_list = "\n".join([
            f"{i+1}. {item['item']}" + 
            (f" (MANDATORY)" if item.get('mandatory') else "")
            for i, item in enumerate(checklist.get('items', []))
        ])
        
        acknowledgment_text = ""
        if acknowledgment_token:
            acknowledgment_text = f"""
            
IMPORTANT: Please acknowledge receipt of this checklist by visiting:
http://localhost:3000/acknowledge/{acknowledgment_token}

This acknowledgment confirms you have received and reviewed the checklist.
            """
        
        return f"""
Hello {poc_name},

Welcome to TVS Automobile Solutions!

This is a reminder for your Monthly Checklist: {checklist['title']}

Description: {checklist.get('description', 'No description')}

Please complete the following items:
{items_list}
{acknowledgment_text}
Thank You,
SCM Admin Team
TVS Automobile Solutions
        """.strip()
    
    def _create_html_email(self, poc_name: str, checklist: Dict, acknowledgment_token: str = None) -> str:
        """Create HTML version of email with acknowledgment button"""
        items_html = ""
        for i, item in enumerate(checklist.get('items', [])):
            mandatory_badge = '<span style="color: red; font-weight: bold;">(MANDATORY)</span>' if item.get('mandatory') else ''
            items_html += f"""
                <tr>
                    <td style="padding: 10px; border-bottom: 1px solid #ddd;">{i+1}. {item['item']} {mandatory_badge}</td>
                </tr>
            """
        
        acknowledgment_section = ""
        if acknowledgment_token:
            acknowledgment_section = f"""
                    <div style="background-color: #e8f5e8; padding: 20px; margin: 20px 0; border-radius: 8px; text-align: center;">
                        <h3 style="color: #2c3e50; margin-top: 0;">Please Acknowledge Receipt</h3>
                        <p style="margin-bottom: 20px;">Click the button below to confirm you have received and reviewed this checklist:</p>
                        <a href="http://localhost:3000/acknowledge/{acknowledgment_token}" 
                           style="display: inline-block; background-color: #28a745; color: white; padding: 15px 30px; 
                                  text-decoration: none; border-radius: 8px; font-weight: bold; font-size: 16px;">
                            ✓ I Acknowledge Receipt
                        </a>
                        <p style="margin-top: 15px; font-size: 12px; color: #666;">
                            If you cannot click the button, copy and paste this link:<br>
                            http://localhost:3000/acknowledge/{acknowledgment_token}
                        </p>
                    </div>
            """
        
        return f"""
        <!DOCTYPE html>
        <html>
        <head>
            <style>
                body {{ font-family: Arial, sans-serif; }}
                .container {{ max-width: 600px; margin: 0 auto; padding: 20px; }}
                .header {{ background-color: #4CAF50; color: white; padding: 20px; text-align: center; }}
                .content {{ background-color: #f9f9f9; padding: 20px; }}
                .checklist-item {{ padding: 10px; border-bottom: 1px solid #ddd; }}
            </style>
        </head>
        <body>
            <div class="container">
                <div class="header">
                    <h2>📋 Monthly Checklist Alert</h2>
                </div>
                <div class="content">
                    <p>Hello <strong>{poc_name}</strong>,</p>
                    <p>Welcome to <strong>TVS Automobile Solutions</strong>!</p>
                    <p>This is a reminder for your <strong>{checklist['title']}</strong> checklist.</p>
                    <p><strong>Description:</strong> {checklist.get('description', 'No description')}</p>
                    <p><strong>Please complete the following items:</strong></p>
                    <table style="width: 100%; border-collapse: collapse; background-color: white; border-radius: 8px;">
                        {items_html}
                    </table>
                    {acknowledgment_section}
                    <p style="margin-top: 20px;">
                        Thank You,<br>
                        SCM Admin Team<br>
                        TVS Automobile Solutions
                    </p>
                </div>
            </div>
        </body>
        </html>
        """
    
    def send_bulk_alerts(self, alerts: List[Dict]) -> Dict[str, bool]:
        """
        Send multiple alert emails
        
        Args:
            alerts: List of alert dictionaries, each containing poc, email, and checklist
            
        Returns:
            Dictionary mapping email addresses to success status
        """
        results = {}
        
        for alert in alerts:
            email = alert['email']
            poc_name = alert.get('name', 'Valued Contact')
            checklist = alert['checklist']
            
            success = self.send_checklist_alert(email, poc_name, checklist)
            results[email] = success
        
        return results


class MockEmailService:
    """Mock email service for testing without actual email sending"""
    
    def __init__(self):
        self.sent_emails = []
        logger.info("Using Mock Email Service for testing")
    
    def send_checklist_alert(self, to_email: str, poc_name: str, checklist: Dict) -> bool:
        """Mock email sending - logs the action instead"""
        logger.info(f"Mock: Would send email to {to_email} for checklist: {checklist['title']}")
        self.sent_emails.append({
            'to_email': to_email,
            'poc_name': poc_name,
            'checklist': checklist,
            'timestamp': datetime.now()
        })
        return True
    
    def send_bulk_alerts(self, alerts: List[Dict]) -> Dict[str, bool]:
        """Mock bulk email sending"""
        results = {}
        for alert in alerts:
            email = alert['email']
            success = self.send_checklist_alert(email, alert.get('name', 'Contact'), alert['checklist'])
            results[email] = success
        return results
