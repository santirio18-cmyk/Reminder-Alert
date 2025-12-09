#!/usr/bin/env python3
"""
AUTOMATIC SCHEDULER - FIXED VERSION
This runs automatically and processes alerts every minute without manual intervention.
"""

import sqlite3
import smtplib
import time
import threading
from datetime import datetime
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
import logging

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

def send_email_automatically(to_email, poc_name, checklist_title):
    """Send email automatically"""
    try:
        msg = MIMEMultipart('alternative')
        msg['Subject'] = f'AUTOMATIC - Monthly Checklist Alert: {checklist_title}'
        msg['From'] = 'santirio18@gmail.com'
        msg['To'] = to_email
        msg['Reply-To'] = 'santirio18@gmail.com'
        
        html_content = f'''
        <html>
        <body style="font-family: Arial, sans-serif; line-height: 1.6; color: #333;">
            <div style="max-width: 600px; margin: 0 auto; padding: 20px;">
                <h2 style="color: #2c3e50;">📋 AUTOMATIC - Monthly Checklist Alert</h2>
                
                <p>Dear <strong>{poc_name}</strong>,</p>
                
                <p>This is an AUTOMATIC reminder for your monthly checklist:</p>
                
                <div style="background: #d4edda; padding: 15px; border-radius: 5px; margin: 20px 0; border-left: 4px solid #28a745;">
                    <h3 style="margin-top: 0; color: #155724;">{checklist_title}</h3>
                    <p><strong>Type:</strong> Monthly Checklist</p>
                    <p><strong>Status:</strong> AUTOMATIC DELIVERY</p>
                </div>
                
                <p>Please ensure all items are completed by the due date.</p>
                
                <p style="margin-top: 30px; font-size: 0.9em; color: #666;">
                    This is an AUTOMATIC message from the Alerts System.<br>
                    Sent at: {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}
                </p>
            </div>
        </body>
        </html>
        '''
        
        text_content = f'''
        AUTOMATIC - Monthly Checklist Alert
        
        Dear {poc_name},
        
        This is an AUTOMATIC reminder for your monthly checklist:
        
        {checklist_title}
        Type: Monthly Checklist
        Status: AUTOMATIC DELIVERY
        
        Please ensure all items are completed by the due date.
        
        This is an AUTOMATIC message from the Alerts System.
        Sent at: {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}
        '''
        
        msg.attach(MIMEText(text_content, 'plain'))
        msg.attach(MIMEText(html_content, 'html'))
        
        server = smtplib.SMTP('smtp.gmail.com', 587)
        server.starttls()
        server.login('santirio18@gmail.com', 'yvpwbhfdoumlniwr')
        server.send_message(msg)
        server.quit()
        
        return True
        
    except Exception as e:
        logger.error(f"Failed to send email to {to_email}: {str(e)}")
        return False

def process_alerts_automatically():
    """Process all unsent alerts automatically"""
    logger.info("🔄 AUTOMATIC PROCESSING STARTED")
    
    try:
        conn = sqlite3.connect('definitive_alerts.db')
        cursor = conn.cursor()
        
        # Get all unsent alerts
        cursor.execute('''
            SELECT sa.id, sa.scheduled_for, sa.email_sent, sa.email_status, sa.notes,
                   p.name as poc_name, p.email as poc_email, c.title as checklist_title
            FROM scheduled_alerts sa
            JOIN pocs p ON sa.poc_id = p.id  
            JOIN checklists c ON sa.checklist_id = c.id
            WHERE sa.email_sent = 0
            ORDER BY sa.id
        ''')
        
        alerts = cursor.fetchall()
        logger.info(f"Found {len(alerts)} unsent alerts")
        
        for alert in alerts:
            logger.info(f"Processing ID {alert[0]}: {alert[5]} ({alert[6]}) - {alert[7]}")
            
            # Send email automatically
            success = send_email_automatically(alert[6], alert[5], alert[7])
            
            if success:
                # Update database
                cursor.execute('''
                    UPDATE scheduled_alerts 
                    SET email_sent = 1, email_status = 'SENT'
                    WHERE id = ?
                ''', (alert[0],))
                conn.commit()
                logger.info(f"✅ ID {alert[0]} SENT AUTOMATICALLY to {alert[6]}")
            else:
                cursor.execute('''
                    UPDATE scheduled_alerts 
                    SET email_sent = 0, email_status = 'FAILED'
                    WHERE id = ?
                ''', (alert[0],))
                conn.commit()
                logger.error(f"❌ ID {alert[0]} FAILED to send to {alert[6]}")
        
        conn.close()
        
        if alerts:
            logger.info(f"🎉 AUTOMATIC PROCESSING COMPLETE - {len(alerts)} alerts processed")
        else:
            logger.info("ℹ️ No unsent alerts found")
            
    except Exception as e:
        logger.error(f"Error in automatic processing: {str(e)}")

def run_automatic_scheduler():
    """Run the automatic scheduler every minute"""
    logger.info("🚀 AUTOMATIC SCHEDULER STARTED")
    logger.info("⏰ Processing alerts every 60 seconds")
    logger.info("📧 No manual intervention required")
    
    while True:
        try:
            process_alerts_automatically()
            time.sleep(60)  # Wait 1 minute
        except Exception as e:
            logger.error(f"Scheduler error: {str(e)}")
            time.sleep(60)

if __name__ == '__main__':
    print("🔧 AUTOMATIC SCHEDULER STARTING")
    print("=" * 50)
    print("📧 Features: Automatic email sending")
    print("⏰ Frequency: Every 60 seconds")
    print("🎯 Target: definitive_alerts.db")
    print("✅ No manual work required")
    print("=" * 50)
    
    # Start the automatic scheduler
    run_automatic_scheduler()


