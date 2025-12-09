#!/usr/bin/env python3
"""
COMPLETE ALERTS SYSTEM - ALL IN ONE
This is the definitive, working solution for your scheduling system.
"""

import os
import sys
import sqlite3
import smtplib
import uuid
import schedule
import time
import threading
from datetime import datetime, timedelta
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from flask import Flask, render_template_string, request, redirect, url_for, flash
from dotenv import load_dotenv
import logging

# Load environment variables
load_dotenv()

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class CompleteAlertsSystem:
    """Complete Alerts System - Everything in one class"""
    
    def __init__(self):
        self.db_path = "alerts_system.db"
        self.init_database()
        self.email_config = self.load_email_config()
        
    def init_database(self):
        """Initialize database with all required tables"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Create tables
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS pocs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                email TEXT NOT NULL UNIQUE,
                department TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS checklists (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                description TEXT,
                checklist_type TEXT NOT NULL,
                frequency TEXT NOT NULL,
                active INTEGER DEFAULT 1,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS checklist_items (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                checklist_id INTEGER NOT NULL,
                item TEXT NOT NULL,
                description TEXT,
                mandatory INTEGER DEFAULT 1,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (checklist_id) REFERENCES checklists (id)
            )
        """)
        
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS poc_checklists (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                poc_id INTEGER NOT NULL,
                checklist_id INTEGER NOT NULL,
                assigned_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (poc_id) REFERENCES pocs (id),
                FOREIGN KEY (checklist_id) REFERENCES checklists (id),
                UNIQUE(poc_id, checklist_id)
            )
        """)
        
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS alert_history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                poc_id INTEGER NOT NULL,
                checklist_id INTEGER NOT NULL,
                sent_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                email_status TEXT DEFAULT 'PENDING',
                email_sent INTEGER DEFAULT 0,
                notes TEXT,
                acknowledgment_token TEXT UNIQUE,
                acknowledged_at TIMESTAMP,
                acknowledged INTEGER DEFAULT 0,
                scheduled_for TIMESTAMP,
                is_scheduled INTEGER DEFAULT 0,
                FOREIGN KEY (poc_id) REFERENCES pocs (id),
                FOREIGN KEY (checklist_id) REFERENCES checklists (id)
            )
        """)
        
        # Add unique constraint for scheduled alerts
        try:
            cursor.execute("""
                CREATE UNIQUE INDEX IF NOT EXISTS unique_scheduled_alert 
                ON alert_history (poc_id, checklist_id, scheduled_for, is_scheduled) 
                WHERE is_scheduled = 1
            """)
        except:
            pass  # Index might already exist
        
        conn.commit()
        conn.close()
        
        # Add sample data if tables are empty
        self.add_sample_data()
    
    def add_sample_data(self):
        """Add sample data if tables are empty"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Check if POCs exist
        cursor.execute("SELECT COUNT(*) FROM pocs")
        if cursor.fetchone()[0] == 0:
            cursor.execute("""
                INSERT INTO pocs (name, email, department) VALUES 
                ('Santhosh', 'santhosh.premkumar@tvs.in', 'IT'),
                ('Santi', 'santirio18@gmail.com', 'Operations')
            """)
        
        # Check if checklists exist
        cursor.execute("SELECT COUNT(*) FROM checklists")
        if cursor.fetchone()[0] == 0:
            cursor.execute("""
                INSERT INTO checklists (title, description, checklist_type, frequency) VALUES 
                ('Monthly Security Review', 'Monthly security checklist for POCs', 'SECURITY', 'MONTHLY'),
                ('Monthly Compliance Audit', 'Monthly compliance verification checklist', 'COMPLIANCE', 'MONTHLY'),
                ('Rental', 'Please Pay', 'SECURITY', 'MONTHLY')
            """)
        
        conn.commit()
        conn.close()
    
    def load_email_config(self):
        """Load email configuration"""
        return {
            'smtp_server': os.getenv('SMTP_SERVER', 'smtp.gmail.com'),
            'smtp_port': int(os.getenv('SMTP_PORT', '587')),
            'sender_email': os.getenv('SENDER_EMAIL', 'santirio18@gmail.com'),
            'sender_password': os.getenv('SENDER_PASSWORD', 'yvpwbhfdoumlniwr'),
            'use_mock': os.getenv('USE_MOCK_EMAIL', 'false').lower() == 'true'
        }
    
    def get_connection(self):
        """Get database connection"""
        return sqlite3.connect(self.db_path)
    
    def get_all_pocs(self):
        """Get all POCs"""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM pocs ORDER BY name")
        rows = cursor.fetchall()
        conn.close()
        
        return [{'id': row[0], 'name': row[1], 'email': row[2], 'department': row[3], 'created_at': row[4]} for row in rows]
    
    def get_all_checklists(self):
        """Get all checklists"""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM checklists WHERE active = 1 ORDER BY title")
        rows = cursor.fetchall()
        conn.close()
        
        return [{'id': row[0], 'title': row[1], 'description': row[2], 'checklist_type': row[3], 'frequency': row[4], 'active': row[5], 'created_at': row[6]} for row in rows]
    
    def schedule_alert(self, poc_id, checklist_id, scheduled_for, notes=None):
        """Schedule an alert with duplicate prevention"""
        # Convert IST time to UTC for storage
        try:
            ist_time = datetime.strptime(scheduled_for, '%Y-%m-%d %H:%M')
            utc_time = ist_time - timedelta(hours=5, minutes=30)
            scheduled_for_utc = utc_time.strftime('%Y-%m-%d %H:%M:%S')
        except:
            scheduled_for_utc = scheduled_for
        
        conn = self.get_connection()
        cursor = conn.cursor()
        
        try:
            # Try to create new alert
            cursor.execute("""
                INSERT INTO alert_history (poc_id, checklist_id, email_sent, email_status, notes, scheduled_for, is_scheduled)
                VALUES (?, ?, 0, 'SCHEDULED', ?, ?, 1)
            """, (poc_id, checklist_id, notes, scheduled_for_utc))
            alert_id = cursor.lastrowid
            conn.commit()
            conn.close()
            return alert_id
            
        except Exception as e:
            # If unique constraint violation, find and return existing alert
            if "UNIQUE constraint failed" in str(e) or "unique_scheduled_alert" in str(e):
                cursor.execute("""
                    SELECT id FROM alert_history 
                    WHERE poc_id = ? AND checklist_id = ? AND scheduled_for = ? AND is_scheduled = 1
                """, (poc_id, checklist_id, scheduled_for_utc))
                existing_alert = cursor.fetchone()
                conn.close()
                if existing_alert:
                    return existing_alert[0]
            # Re-raise other exceptions
            conn.close()
            raise e
    
    def get_all_scheduled_alerts(self):
        """Get all scheduled alerts with proper timezone conversion"""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute("""
            SELECT ah.*, p.name as poc_name, p.email as poc_email, c.title as checklist_title, c.checklist_type
            FROM alert_history ah
            INNER JOIN pocs p ON ah.poc_id = p.id
            INNER JOIN checklists c ON ah.checklist_id = c.id
            WHERE ah.is_scheduled = 1
            ORDER BY ah.scheduled_for DESC
        """)
        rows = cursor.fetchall()
        conn.close()
        
        def convert_utc_to_ist(utc_time_str):
            """Convert UTC time string to IST (UTC+5:30)"""
            if not utc_time_str:
                return None
            try:
                utc_time = datetime.strptime(utc_time_str, '%Y-%m-%d %H:%M:%S')
                ist_time = utc_time + timedelta(hours=5, minutes=30)
                return ist_time.strftime('%Y-%m-%d %H:%M:%S')
            except:
                return utc_time_str
        
        return [{
            'id': row[0],
            'poc_id': row[1],
            'checklist_id': row[2],
            'sent_at': convert_utc_to_ist(row[3]),
            'email_status': row[4],
            'email_sent': row[5],
            'notes': row[6],
            'acknowledgment_token': row[7],
            'acknowledged_at': convert_utc_to_ist(row[8]),
            'acknowledged': row[9],
            'scheduled_for': convert_utc_to_ist(row[10]),
            'is_scheduled': row[11],
            'poc_name': row[12],
            'poc_email': row[13],
            'checklist_title': row[14],
            'checklist_type': row[15]
        } for row in rows]
    
    def send_email(self, to_email, poc_name, checklist, acknowledgment_token=None):
        """Send email alert"""
        if self.email_config['use_mock']:
            logger.info(f"Mock email sent to {to_email} for checklist: {checklist['title']}")
            return True
        
        try:
            msg = MIMEMultipart('alternative')
            msg['Subject'] = f"Monthly Checklist Alert: {checklist['title']}"
            msg['From'] = self.email_config['sender_email']
            msg['To'] = to_email
            
            # Create acknowledgment URL
            ack_url = f"http://localhost:8080/acknowledge/{acknowledgment_token}" if acknowledgment_token else ""
            
            # HTML content
            html_content = f"""
            <html>
            <body style="font-family: Arial, sans-serif; line-height: 1.6; color: #333;">
                <div style="max-width: 600px; margin: 0 auto; padding: 20px;">
                    <h2 style="color: #2c3e50;">📋 Monthly Checklist Alert</h2>
                    
                    <p>Dear <strong>{poc_name}</strong>,</p>
                    
                    <p>This is a reminder for your monthly checklist:</p>
                    
                    <div style="background: #f8f9fa; padding: 15px; border-radius: 5px; margin: 20px 0;">
                        <h3 style="margin-top: 0; color: #495057;">{checklist['title']}</h3>
                        <p><strong>Type:</strong> {checklist['checklist_type']}</p>
                        <p><strong>Frequency:</strong> {checklist['frequency']}</p>
                        <p><strong>Description:</strong> {checklist['description']}</p>
                    </div>
                    
                    <p>Please ensure all items in this checklist are completed by the due date.</p>
                    
                    {f'<div style="text-align: center; margin: 30px 0;"><a href="{ack_url}" style="background: #28a745; color: white; padding: 12px 24px; text-decoration: none; border-radius: 5px; display: inline-block;">✅ Acknowledge Receipt</a></div>' if acknowledgment_token else ''}
                    
                    <p style="margin-top: 30px; font-size: 0.9em; color: #666;">
                        This is an automated message from the Alerts System.<br>
                        If you have any questions, please contact your administrator.
                    </p>
                </div>
            </body>
            </html>
            """
            
            # Plain text content
            text_content = f"""
            Monthly Checklist Alert
            
            Dear {poc_name},
            
            This is a reminder for your monthly checklist:
            
            {checklist['title']}
            Type: {checklist['checklist_type']}
            Frequency: {checklist['frequency']}
            Description: {checklist['description']}
            
            Please ensure all items in this checklist are completed by the due date.
            
            {f'Acknowledgment URL: {ack_url}' if acknowledgment_token else ''}
            
            This is an automated message from the Alerts System.
            """
            
            # Attach parts
            text_part = MIMEText(text_content, 'plain')
            html_part = MIMEText(html_content, 'html')
            
            msg.attach(text_part)
            msg.attach(html_part)
            
            # Send email
            server = smtplib.SMTP(self.email_config['smtp_server'], self.email_config['smtp_port'])
            server.starttls()
            server.login(self.email_config['sender_email'], self.email_config['sender_password'])
            server.send_message(msg)
            server.quit()
            
            logger.info(f"Email sent successfully to {to_email} for checklist: {checklist['title']}")
            return True
            
        except Exception as e:
            logger.error(f"Failed to send email to {to_email}: {str(e)}")
            return False
    
    def process_scheduled_alerts(self):
        """Process scheduled alerts that are ready to be sent"""
        logger.info(f"Processing scheduled alerts at {datetime.now()}")
        
        try:
            conn = self.get_connection()
            cursor = conn.cursor()
            
            # Get scheduled alerts that are ready (UTC comparison)
            now_utc = datetime.now() - timedelta(hours=5, minutes=30)  # Convert IST to UTC
            cursor.execute("""
                SELECT ah.*, p.name as poc_name, p.email as poc_email, c.title as checklist_title, c.checklist_type
                FROM alert_history ah
                INNER JOIN pocs p ON ah.poc_id = p.id
                INNER JOIN checklists c ON ah.checklist_id = c.id
                WHERE ah.is_scheduled = 1 AND ah.email_sent = 0 AND ah.scheduled_for <= ?
                ORDER BY ah.scheduled_for ASC
            """, (now_utc.strftime('%Y-%m-%d %H:%M:%S'),))
            
            alerts = cursor.fetchall()
            conn.close()
            
            alerts_sent = 0
            alerts_failed = 0
            
            for alert in alerts:
                # Double-check that the alert is still unsent
                conn = self.get_connection()
                cursor = conn.cursor()
                cursor.execute("SELECT email_sent FROM alert_history WHERE id = ?", (alert[0],))
                current_status = cursor.fetchone()
                conn.close()
                
                if not current_status or current_status[0] == 1:
                    logger.warning(f"Alert {alert[0]} already processed, skipping")
                    continue
                
                # Generate acknowledgment token
                acknowledgment_token = str(uuid.uuid4())
                
                # Prepare checklist data
                checklist = {
                    'title': alert[14],
                    'checklist_type': alert[15],
                    'frequency': 'MONTHLY',
                    'description': 'Monthly checklist reminder'
                }
                
                # Send email
                success = self.send_email(
                    alert[13],  # poc_email
                    alert[12],  # poc_name
                    checklist,
                    acknowledgment_token
                )
                
                # Update alert status
                conn = self.get_connection()
                cursor = conn.cursor()
                cursor.execute("""
                    UPDATE alert_history 
                    SET email_sent = ?, email_status = ?, acknowledgment_token = ?, sent_at = CURRENT_TIMESTAMP
                    WHERE id = ?
                """, (1 if success else 0, 'SENT' if success else 'FAILED', acknowledgment_token, alert[0]))
                conn.commit()
                conn.close()
                
                if success:
                    alerts_sent += 1
                    logger.info(f"Scheduled alert sent to {alert[13]} for checklist: {checklist['title']}")
                else:
                    alerts_failed += 1
                    logger.error(f"Failed to send scheduled alert to {alert[13]}")
            
            if alerts:
                logger.info(f"Scheduled alerts processed. Sent: {alerts_sent}, Failed: {alerts_failed}")
            else:
                logger.info("No scheduled alerts ready to be sent")
                
        except Exception as e:
            logger.error(f"Error processing scheduled alerts: {str(e)}")
    
    def acknowledge_alert(self, token):
        """Mark alert as acknowledged"""
        conn = self.get_connection()
        cursor = conn.cursor()
        try:
            cursor.execute("""
                UPDATE alert_history 
                SET acknowledged = 1, acknowledged_at = CURRENT_TIMESTAMP 
                WHERE acknowledgment_token = ? AND acknowledged = 0
            """, (token,))
            success = cursor.rowcount > 0
            conn.commit()
            conn.close()
            return success
        except Exception as e:
            conn.close()
            logger.error(f"Error acknowledging alert: {str(e)}")
            return False

# Initialize the system
system = CompleteAlertsSystem()

# Create Flask app
app = Flask(__name__)
app.secret_key = 'your-secret-key-here'

@app.route('/')
def dashboard():
    """Main dashboard"""
    pocs = system.get_all_pocs()
    checklists = system.get_all_checklists()
    scheduled_alerts = system.get_all_scheduled_alerts()
    
    total_pocs = len(pocs)
    total_checklists = len(checklists)
    total_scheduled = len(scheduled_alerts)
    pending_alerts = sum(1 for alert in scheduled_alerts if alert['email_sent'] == 0)
    sent_alerts = sum(1 for alert in scheduled_alerts if alert['email_sent'] == 1)
    
    html = f"""
    <!DOCTYPE html>
    <html>
    <head>
        <title>Alerts System Dashboard</title>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <style>
            body {{ font-family: Arial, sans-serif; margin: 20px; background-color: #f5f5f5; }}
            .container {{ max-width: 1200px; margin: 0 auto; }}
            .header {{ background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); color: white; padding: 20px; border-radius: 8px; margin-bottom: 20px; }}
            .stats {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(200px, 1fr)); gap: 20px; margin-bottom: 30px; }}
            .stat-card {{ background: white; padding: 20px; border-radius: 8px; box-shadow: 0 2px 10px rgba(0,0,0,0.1); text-align: center; }}
            .stat-number {{ font-size: 2em; font-weight: bold; color: #2c3e50; }}
            .stat-label {{ color: #666; margin-top: 5px; }}
            .section {{ background: white; padding: 20px; border-radius: 8px; box-shadow: 0 2px 10px rgba(0,0,0,0.1); margin-bottom: 20px; }}
            .btn {{ background: #007bff; color: white; padding: 10px 20px; text-decoration: none; border-radius: 5px; display: inline-block; margin: 5px; }}
            .btn:hover {{ background: #0056b3; }}
            table {{ width: 100%; border-collapse: collapse; margin-top: 15px; }}
            th, td {{ border: 1px solid #ddd; padding: 12px; text-align: left; }}
            th {{ background-color: #f8f9fa; }}
            .status {{ padding: 4px 8px; border-radius: 4px; font-weight: bold; }}
            .scheduled {{ background-color: #ffc107; color: #000; }}
            .sent {{ background-color: #28a745; color: white; }}
        </style>
    </head>
    <body>
        <div class="container">
            <div class="header">
                <h1>📅 Alerts System Dashboard</h1>
                <p>Complete scheduling and alert management system</p>
            </div>
            
            <div class="stats">
                <div class="stat-card">
                    <div class="stat-number">{total_pocs}</div>
                    <div class="stat-label">POCs</div>
                </div>
                <div class="stat-card">
                    <div class="stat-number">{total_checklists}</div>
                    <div class="stat-label">Checklists</div>
                </div>
                <div class="stat-card">
                    <div class="stat-number">{total_scheduled}</div>
                    <div class="stat-label">Scheduled Alerts</div>
                </div>
                <div class="stat-card">
                    <div class="stat-number">{pending_alerts}</div>
                    <div class="stat-label">Pending</div>
                </div>
                <div class="stat-card">
                    <div class="stat-number">{sent_alerts}</div>
                    <div class="stat-label">Sent</div>
                </div>
            </div>
            
            <div class="section">
                <h2>📅 Schedule New Alert</h2>
                <form method="POST" action="/schedule">
                    <table>
                        <tr>
                            <td><label for="poc_id">POC:</label></td>
                            <td>
                                <select name="poc_id" id="poc_id" required style="width: 100%; padding: 8px;">
                                    <option value="">Choose a POC...</option>
                                    {''.join([f'<option value="{poc["id"]}">{poc["name"]} ({poc["email"]})</option>' for poc in pocs])}
                                </select>
                            </td>
                        </tr>
                        <tr>
                            <td><label for="checklist_id">Checklist:</label></td>
                            <td>
                                <select name="checklist_id" id="checklist_id" required style="width: 100%; padding: 8px;">
                                    <option value="">Choose a checklist...</option>
                                    {''.join([f'<option value="{checklist["id"]}">{checklist["title"]} ({checklist["checklist_type"]})</option>' for checklist in checklists])}
                                </select>
                            </td>
                        </tr>
                        <tr>
                            <td><label for="scheduled_date">Date:</label></td>
                            <td><input type="date" name="scheduled_date" id="scheduled_date" required style="width: 100%; padding: 8px;"></td>
                        </tr>
                        <tr>
                            <td><label for="scheduled_time">Time:</label></td>
                            <td><input type="time" name="scheduled_time" id="scheduled_time" required style="width: 100%; padding: 8px;"></td>
                        </tr>
                        <tr>
                            <td><label for="notes">Notes:</label></td>
                            <td><input type="text" name="notes" id="notes" placeholder="Optional notes" style="width: 100%; padding: 8px;"></td>
                        </tr>
                        <tr>
                            <td colspan="2" style="text-align: center;">
                                <button type="submit" class="btn">📅 Schedule Alert</button>
                            </td>
                        </tr>
                    </table>
                </form>
            </div>
            
            <div class="section">
                <h2>📋 Scheduled Alerts</h2>
                {f'''
                <table>
                    <thead>
                        <tr>
                            <th>ID</th>
                            <th>POC</th>
                            <th>Checklist</th>
                            <th>Scheduled For</th>
                            <th>Status</th>
                            <th>Notes</th>
                        </tr>
                    </thead>
                    <tbody>
                        {''.join([f'''
                        <tr>
                            <td>{alert["id"]}</td>
                            <td>{alert["poc_name"]}<br><small>{alert["poc_email"]}</small></td>
                            <td>{alert["checklist_title"]}<br><small>{alert["checklist_type"]}</small></td>
                            <td>{alert["scheduled_for"]}</td>
                            <td><span class="status {'sent' if alert['email_sent'] == 1 else 'scheduled'}">{'✅ SENT' if alert['email_sent'] == 1 else '⏳ SCHEDULED'}</span></td>
                            <td>{alert["notes"] or 'No notes'}</td>
                        </tr>
                        ''' for alert in scheduled_alerts])}
                    </tbody>
                </table>
                ''' if scheduled_alerts else '<p>No scheduled alerts found.</p>'}
            </div>
        </div>
    </body>
    </html>
    """
    return html

@app.route('/schedule', methods=['POST'])
def create_schedule():
    """Create a scheduled alert"""
    try:
        poc_id = int(request.form['poc_id'])
        checklist_id = int(request.form['checklist_id'])
        scheduled_date = request.form['scheduled_date']
        scheduled_time = request.form['scheduled_time']
        notes = request.form.get('notes', '')
        
        # Combine date and time
        scheduled_for = f"{scheduled_date} {scheduled_time}"
        
        # Schedule the alert
        alert_id = system.schedule_alert(poc_id, checklist_id, scheduled_for, notes)
        
        flash(f'Alert scheduled successfully for {scheduled_for}!', 'success')
        
    except Exception as e:
        flash(f'Error scheduling alert: {str(e)}', 'error')
    
    return redirect(url_for('dashboard'))

@app.route('/acknowledge/<token>')
def acknowledge(token):
    """Handle acknowledgment"""
    success = system.acknowledge_alert(token)
    
    html = """
    <!DOCTYPE html>
    <html>
    <head>
        <title>Acknowledgment</title>
        <meta charset="UTF-8">
        <style>
            body { font-family: Arial, sans-serif; text-align: center; padding: 50px; background-color: #f5f5f5; }
            .container { max-width: 500px; margin: 0 auto; background: white; padding: 30px; border-radius: 8px; box-shadow: 0 2px 10px rgba(0,0,0,0.1); }
            .success { color: #28a745; }
            .error { color: #dc3545; }
        </style>
    </head>
    <body>
        <div class="container">
    """
    
    if success:
        html += """
            <h2 class="success">✅ Acknowledgment Successful!</h2>
            <p>Thank you for acknowledging receipt of this checklist.</p>
        """
    else:
        html += """
            <h2 class="error">❌ Acknowledgment Failed</h2>
            <p>This acknowledgment link is invalid or has already been used.</p>
        """
    
    html += """
        </div>
    </body>
    </html>
    """
    
    return html

def run_scheduler():
    """Run the scheduler in background"""
    schedule.every().minute.do(system.process_scheduled_alerts)
    
    while True:
        schedule.run_pending()
        time.sleep(1)

if __name__ == '__main__':
    print("🚀 STARTING COMPLETE ALERTS SYSTEM")
    print("=" * 50)
    print("📱 Dashboard: http://localhost:8080")
    print("📧 Email Service: " + ("Mock" if system.email_config['use_mock'] else "Real"))
    print("=" * 50)
    
    # Start scheduler in background thread
    scheduler_thread = threading.Thread(target=run_scheduler, daemon=True)
    scheduler_thread.start()
    
    # Start Flask app
    app.run(host='0.0.0.0', port=8080, debug=True)


