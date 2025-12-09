#!/usr/bin/env python3
"""
FIXED ALERTS SYSTEM - END TO END SOLUTION
This version fixes all identified issues with proper field mapping and error handling.
"""

import os
import sqlite3
import uuid
import smtplib
import time
import threading
from datetime import datetime, timedelta
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from flask import Flask, request, redirect, url_for, flash, render_template_string
from dotenv import load_dotenv
import logging

# Load environment variables
load_dotenv()

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = Flask(__name__)
app.secret_key = 'your-secret-key-here'

# Database setup
def init_db():
    conn = sqlite3.connect('fixed_alerts.db')
    cursor = conn.cursor()
    
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS pocs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT NOT NULL,
            department TEXT
        )
    """)
    
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS checklists (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            description TEXT,
            checklist_type TEXT NOT NULL,
            frequency TEXT NOT NULL
        )
    """)
    
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS scheduled_alerts (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            poc_id INTEGER NOT NULL,
            checklist_id INTEGER NOT NULL,
            scheduled_for TEXT NOT NULL,
            notes TEXT,
            email_sent INTEGER DEFAULT 0,
            email_status TEXT DEFAULT 'SCHEDULED',
            acknowledgment_token TEXT,
            acknowledged INTEGER DEFAULT 0,
            sent_at TIMESTAMP,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (poc_id) REFERENCES pocs (id),
            FOREIGN KEY (checklist_id) REFERENCES checklists (id)
        )
    """)
    
    # Add sample data
    cursor.execute("SELECT COUNT(*) FROM pocs")
    if cursor.fetchone()[0] == 0:
        cursor.execute("""
            INSERT INTO pocs (name, email, department) VALUES 
            ('Santhosh', 'santhosh.premkumar@tvs.in', 'IT'),
            ('Santi', 'santirio18@gmail.com', 'Operations')
        """)
    
    cursor.execute("SELECT COUNT(*) FROM checklists")
    if cursor.fetchone()[0] == 0:
        cursor.execute("""
            INSERT INTO checklists (title, description, checklist_type, frequency) VALUES 
            ('Monthly Security Review', 'Monthly security checklist for POCs', 'SECURITY', 'MONTHLY'),
            ('Monthly Compliance Audit', 'Monthly compliance verification checklist', 'COMPLIANCE', 'MONTHLY'),
            ('Rental Payment', 'Please Pay Monthly Rental', 'FINANCE', 'MONTHLY')
        """)
    
    conn.commit()
    conn.close()

def get_pocs():
    conn = sqlite3.connect('fixed_alerts.db')
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM pocs ORDER BY name")
    rows = cursor.fetchall()
    conn.close()
    return [{'id': row[0], 'name': row[1], 'email': row[2], 'department': row[3]} for row in rows]

def get_checklists():
    conn = sqlite3.connect('fixed_alerts.db')
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM checklists ORDER BY title")
    rows = cursor.fetchall()
    conn.close()
    return [{'id': row[0], 'title': row[1], 'description': row[2], 'checklist_type': row[3], 'frequency': row[4]} for row in rows]

def get_scheduled_alerts():
    conn = sqlite3.connect('fixed_alerts.db')
    cursor = conn.cursor()
    cursor.execute("""
        SELECT sa.id, sa.poc_id, sa.checklist_id, sa.scheduled_for, sa.notes, 
               sa.email_sent, sa.email_status, sa.acknowledgment_token, sa.acknowledged,
               p.name as poc_name, p.email as poc_email, c.title as checklist_title, c.checklist_type
        FROM scheduled_alerts sa
        JOIN pocs p ON sa.poc_id = p.id
        JOIN checklists c ON sa.checklist_id = c.id
        ORDER BY sa.created_at DESC
    """)
    rows = cursor.fetchall()
    conn.close()
    return [{
        'id': row[0], 'poc_id': row[1], 'checklist_id': row[2], 'scheduled_for': row[3],
        'notes': row[4], 'email_sent': row[5], 'email_status': row[6], 'acknowledgment_token': row[7],
        'acknowledged': row[8], 'poc_name': row[9], 'poc_email': row[10], 
        'checklist_title': row[11], 'checklist_type': row[12]
    } for row in rows]

def add_scheduled_alert(poc_id, checklist_id, scheduled_for, notes):
    conn = sqlite3.connect('fixed_alerts.db')
    cursor = conn.cursor()
    
    # Check for existing duplicate
    cursor.execute("""
        SELECT id FROM scheduled_alerts 
        WHERE poc_id = ? AND checklist_id = ? AND scheduled_for = ? AND email_sent = 0
    """, (poc_id, checklist_id, scheduled_for))
    
    existing = cursor.fetchone()
    if existing:
        conn.close()
        return f"DUPLICATE_EXISTS_{existing[0]}"
    
    acknowledgment_token = str(uuid.uuid4())
    cursor.execute("""
        INSERT INTO scheduled_alerts (poc_id, checklist_id, scheduled_for, notes, acknowledgment_token)
        VALUES (?, ?, ?, ?, ?)
    """, (poc_id, checklist_id, scheduled_for, notes, acknowledgment_token))
    conn.commit()
    conn.close()
    return acknowledgment_token

def add_poc(name, email, department):
    conn = sqlite3.connect('fixed_alerts.db')
    cursor = conn.cursor()
    cursor.execute("""
        INSERT INTO pocs (name, email, department)
        VALUES (?, ?, ?)
    """, (name, email, department))
    conn.commit()
    conn.close()

def add_checklist(title, description, checklist_type, frequency):
    conn = sqlite3.connect('fixed_alerts.db')
    cursor = conn.cursor()
    cursor.execute("""
        INSERT INTO checklists (title, description, checklist_type, frequency)
        VALUES (?, ?, ?, ?)
    """, (title, description, checklist_type, frequency))
    conn.commit()
    conn.close()

def load_email_config():
    """Load email configuration"""
    return {
        'smtp_server': os.getenv('SMTP_SERVER', 'smtp.gmail.com'),
        'smtp_port': int(os.getenv('SMTP_PORT', '587')),
        'sender_email': os.getenv('SENDER_EMAIL', 'santirio18@gmail.com'),
        'sender_password': os.getenv('SENDER_PASSWORD', 'yvpwbhfdoumlniwr'),
        'use_mock': os.getenv('USE_MOCK_EMAIL', 'false').lower() == 'true'
    }

def send_email(to_email, poc_name, checklist, acknowledgment_token=None):
    """Send email alert"""
    email_config = load_email_config()
    
    if email_config['use_mock']:
        logger.info(f"Mock email sent to {to_email} for checklist: {checklist['title']}")
        return True
    
    try:
        msg = MIMEMultipart('alternative')
        msg['Subject'] = f"Monthly Checklist Alert: {checklist['title']}"
        msg['From'] = email_config['sender_email']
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
        server = smtplib.SMTP(email_config['smtp_server'], email_config['smtp_port'])
        server.starttls()
        server.login(email_config['sender_email'], email_config['sender_password'])
        server.send_message(msg)
        server.quit()
        
        logger.info(f"Email sent successfully to {to_email} for checklist: {checklist['title']}")
        return True
        
    except Exception as e:
        logger.error(f"Failed to send email to {to_email}: {str(e)}")
        return False

def process_scheduled_alerts():
    """Process scheduled alerts that are ready to be sent - FIXED VERSION"""
    logger.info(f"Processing scheduled alerts at {datetime.now()}")
    
    try:
        conn = sqlite3.connect('fixed_alerts.db')
        cursor = conn.cursor()
        
        # Get scheduled alerts that are ready - FIXED QUERY WITH EXPLICIT FIELDS
        now = datetime.now()
        cursor.execute("""
            SELECT sa.id, sa.poc_id, sa.checklist_id, sa.scheduled_for, sa.notes, 
                   sa.email_sent, sa.email_status, sa.acknowledgment_token, sa.acknowledged,
                   p.name as poc_name, p.email as poc_email, 
                   c.title as checklist_title, c.checklist_type, c.description
            FROM scheduled_alerts sa
            INNER JOIN pocs p ON sa.poc_id = p.id
            INNER JOIN checklists c ON sa.checklist_id = c.id
            WHERE sa.email_sent = 0 AND sa.scheduled_for <= ?
            ORDER BY sa.scheduled_for ASC
        """, (now.strftime('%Y-%m-%d %H:%M'),))
        
        alerts = cursor.fetchall()
        conn.close()
        
        alerts_sent = 0
        alerts_failed = 0
        
        for alert in alerts:
            # Double-check that the alert is still unsent
            conn = sqlite3.connect('fixed_alerts.db')
            cursor = conn.cursor()
            cursor.execute("SELECT email_sent FROM scheduled_alerts WHERE id = ?", (alert[0],))
            current_status = cursor.fetchone()
            conn.close()
            
            if not current_status or current_status[0] == 1:
                logger.warning(f"Alert {alert[0]} already processed, skipping")
                continue
            
            # Prepare checklist data - CORRECT FIELD MAPPING
            checklist = {
                'title': alert[11],           # checklist_title
                'checklist_type': alert[12],  # checklist_type
                'frequency': 'MONTHLY',
                'description': alert[13] or 'Monthly checklist reminder'  # description
            }
            
            # Send email - CORRECT FIELD MAPPING
            success = send_email(
                alert[10],  # poc_email
                alert[9],   # poc_name
                checklist,
                alert[7]    # acknowledgment_token
            )
            
            # Update alert status - FIXED QUERY
            conn = sqlite3.connect('fixed_alerts.db')
            cursor = conn.cursor()
            cursor.execute("""
                UPDATE scheduled_alerts 
                SET email_sent = ?, email_status = ?, sent_at = CURRENT_TIMESTAMP
                WHERE id = ?
            """, (1 if success else 0, 'SENT' if success else 'FAILED', alert[0]))
            conn.commit()
            conn.close()
            
            if success:
                alerts_sent += 1
                logger.info(f"Scheduled alert sent to {alert[10]} for checklist: {checklist['title']}")
            else:
                alerts_failed += 1
                logger.error(f"Failed to send scheduled alert to {alert[10]}")
        
        if alerts:
            logger.info(f"Scheduled alerts processed. Sent: {alerts_sent}, Failed: {alerts_failed}")
        else:
            logger.info("No scheduled alerts ready to be sent")
            
    except Exception as e:
        logger.error(f"Error processing scheduled alerts: {str(e)}")

def run_scheduler():
    """Run the scheduler in background - FIXED VERSION"""
    while True:
        try:
            process_scheduled_alerts()
            time.sleep(60)  # Wait 1 minute
        except Exception as e:
            logger.error(f"Scheduler error: {str(e)}")
            time.sleep(60)

@app.route('/')
def index():
    pocs = get_pocs()
    checklists = get_checklists()
    alerts = get_scheduled_alerts()
    
    # Build options
    poc_options = ''.join([f'<option value="{p["id"]}">{p["name"]} ({p["email"]})</option>' for p in pocs])
    checklist_options = ''.join([f'<option value="{c["id"]}">{c["title"]} ({c["checklist_type"]})</option>' for c in checklists])
    
    # Build alerts table
    alerts_html = ""
    if alerts:
        alerts_html = """
        <table style="width:100%; border-collapse:collapse; margin:20px 0;">
            <thead>
                <tr style="background-color:#f2f2f2;">
                    <th style="border:1px solid #ddd; padding:12px;">ID</th>
                    <th style="border:1px solid #ddd; padding:12px;">POC</th>
                    <th style="border:1px solid #ddd; padding:12px;">Checklist</th>
                    <th style="border:1px solid #ddd; padding:12px;">Scheduled For</th>
                    <th style="border:1px solid #ddd; padding:12px;">Status</th>
                    <th style="border:1px solid #ddd; padding:12px;">Acknowledgment</th>
                    <th style="border:1px solid #ddd; padding:12px;">Notes</th>
                </tr>
            </thead>
            <tbody>
        """
        
        for alert in alerts:
            status = "✅ SENT" if alert['email_sent'] == 1 else "⏳ SCHEDULED"
            status_color = "#28a745" if alert['email_sent'] == 1 else "#ffc107"
            ack_status = "✅ ACKNOWLEDGED" if alert['acknowledged'] == 1 else "⏳ PENDING"
            ack_color = "#28a745" if alert['acknowledged'] == 1 else "#dc3545"
            
            alerts_html += f"""
                <tr>
                    <td style="border:1px solid #ddd; padding:12px;">{alert['id']}</td>
                    <td style="border:1px solid #ddd; padding:12px;">
                        {alert['poc_name']}<br>
                        <small style="color:#666;">{alert['poc_email']}</small>
                    </td>
                    <td style="border:1px solid #ddd; padding:12px;">
                        {alert['checklist_title']}<br>
                        <small style="color:#666;">{alert['checklist_type']}</small>
                    </td>
                    <td style="border:1px solid #ddd; padding:12px;">{alert['scheduled_for']}</td>
                    <td style="border:1px solid #ddd; padding:12px;">
                        <span style="background-color:{status_color}; color:white; padding:4px 8px; border-radius:4px; font-weight:bold;">
                            {status}
                        </span>
                    </td>
                    <td style="border:1px solid #ddd; padding:12px;">
                        <span style="background-color:{ack_color}; color:white; padding:4px 8px; border-radius:4px; font-weight:bold;">
                            {ack_status}
                        </span>
                    </td>
                    <td style="border:1px solid #ddd; padding:12px;">{alert['notes'] or 'No notes'}</td>
                </tr>
            """
        
        alerts_html += """
            </tbody>
        </table>
        """
    else:
        alerts_html = "<p style='text-align:center; color:#666; font-size:18px; margin:40px 0;'>No scheduled alerts found. Create your first alert below!</p>"
    
    html = f"""
    <!DOCTYPE html>
    <html>
    <head>
        <title>Fixed Alerts System</title>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <style>
            body {{ 
                font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif; 
                margin: 0; 
                padding: 20px; 
                background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                min-height: 100vh;
            }}
            .container {{ 
                max-width: 1200px; 
                margin: 0 auto; 
                background: white; 
                border-radius: 12px; 
                box-shadow: 0 10px 30px rgba(0,0,0,0.2);
                overflow: hidden;
            }}
            .header {{ 
                background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); 
                color: white; 
                padding: 30px; 
                text-align: center;
            }}
            .header h1 {{ margin: 0; font-size: 2.5em; }}
            .header p {{ margin: 10px 0 0 0; font-size: 1.2em; opacity: 0.9; }}
            .stats {{ 
                display: grid; 
                grid-template-columns: repeat(auto-fit, minmax(200px, 1fr)); 
                gap: 20px; 
                padding: 30px;
                background: #f8f9fa;
            }}
            .stat-card {{ 
                background: white; 
                padding: 25px; 
                border-radius: 10px; 
                box-shadow: 0 5px 15px rgba(0,0,0,0.1); 
                text-align: center;
                border-left: 4px solid #667eea;
            }}
            .stat-number {{ font-size: 2.5em; font-weight: bold; color: #2c3e50; margin-bottom: 10px; }}
            .stat-label {{ color: #666; font-size: 1.1em; }}
            .form-section {{ 
                background: white; 
                padding: 30px; 
                margin: 20px;
                border-radius: 10px;
                box-shadow: 0 5px 15px rgba(0,0,0,0.1);
            }}
            .form-section h2 {{ color: #2c3e50; margin-bottom: 20px; }}
            table {{ width: 100%; border-collapse: collapse; margin: 20px 0; }}
            th, td {{ border: 1px solid #ddd; padding: 12px; text-align: left; }}
            th {{ background-color: #f8f9fa; font-weight: bold; }}
            input, select {{ 
                width: 100%; 
                padding: 12px; 
                margin: 8px 0; 
                border: 2px solid #e9ecef; 
                border-radius: 8px; 
                font-size: 16px;
                transition: border-color 0.3s;
            }}
            input:focus, select:focus {{ 
                outline: none; 
                border-color: #667eea; 
                box-shadow: 0 0 0 3px rgba(102, 126, 234, 0.1);
            }}
            button {{ 
                background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); 
                color: white; 
                padding: 15px 30px; 
                border: none; 
                border-radius: 8px; 
                cursor: pointer; 
                font-size: 16px;
                font-weight: bold;
                transition: transform 0.2s;
            }}
            button:hover {{ transform: translateY(-2px); }}
            .success {{ color: #28a745; font-weight: bold; }}
            .error {{ color: #dc3545; font-weight: bold; }}
        </style>
    </head>
    <body>
        <div class="container">
            <div class="header">
                <h1>🔧 Fixed Alerts System</h1>
                <p>End-to-end working solution with proper field mapping</p>
            </div>
            
            <div class="stats">
                <div class="stat-card">
                    <div class="stat-number">{len(pocs)}</div>
                    <div class="stat-label">POCs</div>
                </div>
                <div class="stat-card">
                    <div class="stat-number">{len(checklists)}</div>
                    <div class="stat-label">Checklists</div>
                </div>
                <div class="stat-card">
                    <div class="stat-number">{len(alerts)}</div>
                    <div class="stat-label">Scheduled Alerts</div>
                </div>
                <div class="stat-card">
                    <div class="stat-number">{sum(1 for a in alerts if a['email_sent'] == 0)}</div>
                    <div class="stat-label">Pending</div>
                </div>
                <div class="stat-card">
                    <div class="stat-number">{sum(1 for a in alerts if a['email_sent'] == 1)}</div>
                    <div class="stat-label">Sent</div>
                </div>
            </div>
            
            <div class="form-section">
                <h2>👥 Add New POC</h2>
                <form method="POST" action="/add_poc">
                    <table>
                        <tr>
                            <td style="width:150px;"><label><strong>Name:</strong></label></td>
                            <td><input type="text" name="name" required placeholder="POC Name"></td>
                        </tr>
                        <tr>
                            <td><label><strong>Email:</strong></label></td>
                            <td><input type="email" name="email" required placeholder="email@example.com"></td>
                        </tr>
                        <tr>
                            <td><label><strong>Department:</strong></label></td>
                            <td><input type="text" name="department" placeholder="Department (optional)"></td>
                        </tr>
                        <tr>
                            <td colspan="2" style="text-align: center; padding: 20px;">
                                <button type="submit">👥 Add POC</button>
                            </td>
                        </tr>
                    </table>
                </form>
            </div>
            
            <div class="form-section">
                <h2>📋 Add New Checklist</h2>
                <form method="POST" action="/add_checklist">
                    <table>
                        <tr>
                            <td style="width:150px;"><label><strong>Title:</strong></label></td>
                            <td><input type="text" name="title" required placeholder="Checklist Title"></td>
                        </tr>
                        <tr>
                            <td><label><strong>Description:</strong></label></td>
                            <td><input type="text" name="description" placeholder="Description (optional)"></td>
                        </tr>
                        <tr>
                            <td><label><strong>Type:</strong></label></td>
                            <td>
                                <select name="checklist_type" required>
                                    <option value="">Choose type...</option>
                                    <option value="SECURITY">Security</option>
                                    <option value="COMPLIANCE">Compliance</option>
                                    <option value="FINANCE">Finance</option>
                                    <option value="OPERATIONS">Operations</option>
                                    <option value="MAINTENANCE">Maintenance</option>
                                </select>
                            </td>
                        </tr>
                        <tr>
                            <td><label><strong>Frequency:</strong></label></td>
                            <td>
                                <select name="frequency" required>
                                    <option value="">Choose frequency...</option>
                                    <option value="DAILY">Daily</option>
                                    <option value="WEEKLY">Weekly</option>
                                    <option value="MONTHLY">Monthly</option>
                                    <option value="QUARTERLY">Quarterly</option>
                                    <option value="YEARLY">Yearly</option>
                                </select>
                            </td>
                        </tr>
                        <tr>
                            <td colspan="2" style="text-align: center; padding: 20px;">
                                <button type="submit">📋 Add Checklist</button>
                            </td>
                        </tr>
                    </table>
                </form>
            </div>
            
            <div class="form-section">
                <h2>📅 Schedule New Alert</h2>
                <form method="POST" action="/schedule">
                    <table>
                        <tr>
                            <td style="width:150px;"><label><strong>POC:</strong></label></td>
                            <td><select name="poc_id" required><option value="">Choose a POC...</option>{poc_options}</select></td>
                        </tr>
                        <tr>
                            <td><label><strong>Checklist:</strong></label></td>
                            <td><select name="checklist_id" required><option value="">Choose a checklist...</option>{checklist_options}</select></td>
                        </tr>
                        <tr>
                            <td><label><strong>Date:</strong></label></td>
                            <td><input type="date" name="scheduled_date" required></td>
                        </tr>
                        <tr>
                            <td><label><strong>Time:</strong></label></td>
                            <td><input type="time" name="scheduled_time" required></td>
                        </tr>
                        <tr>
                            <td><label><strong>Notes:</strong></label></td>
                            <td><input type="text" name="notes" placeholder="Optional notes about this alert"></td>
                        </tr>
                        <tr>
                            <td colspan="2" style="text-align: center; padding: 20px;">
                                <button type="submit">📅 Schedule Alert</button>
                            </td>
                        </tr>
                    </table>
                </form>
            </div>
            
            <div class="form-section">
                <h2>📋 Scheduled Alerts ({len(alerts)} total)</h2>
                {alerts_html}
            </div>
        </div>
    </body>
    </html>
    """
    return html

@app.route('/schedule', methods=['POST'])
def schedule():
    try:
        poc_id = request.form['poc_id']
        checklist_id = request.form['checklist_id']
        scheduled_date = request.form['scheduled_date']
        scheduled_time = request.form['scheduled_time']
        notes = request.form.get('notes', '')
        
        print(f"DEBUG: Received form data - poc_id: {poc_id}, checklist_id: {checklist_id}, date: {scheduled_date}, time: {scheduled_time}")
        
        scheduled_for = f"{scheduled_date} {scheduled_time}"
        result = add_scheduled_alert(poc_id, checklist_id, scheduled_for, notes)
        
        print(f"DEBUG: add_scheduled_alert returned: {result}")
        
        if result.startswith("DUPLICATE_EXISTS_"):
            flash(f'⚠️ Duplicate alert already exists for {scheduled_for}!', 'warning')
        else:
            flash(f'✅ Alert scheduled successfully for {scheduled_for}!', 'success')
    except Exception as e:
        print(f"DEBUG: Error in schedule route: {str(e)}")
        flash(f'❌ Error scheduling alert: {str(e)}', 'error')
    
    return redirect(url_for('index'))

@app.route('/add_poc', methods=['POST'])
def add_poc_route():
    try:
        name = request.form['name']
        email = request.form['email']
        department = request.form.get('department', '')
        
        add_poc(name, email, department)
        flash(f'✅ POC "{name}" added successfully!', 'success')
    except Exception as e:
        flash(f'❌ Error adding POC: {str(e)}', 'error')
    
    return redirect(url_for('index'))

@app.route('/add_checklist', methods=['POST'])
def add_checklist_route():
    try:
        title = request.form['title']
        description = request.form.get('description', '')
        checklist_type = request.form['checklist_type']
        frequency = request.form['frequency']
        
        add_checklist(title, description, checklist_type, frequency)
        flash(f'✅ Checklist "{title}" added successfully!', 'success')
    except Exception as e:
        flash(f'❌ Error adding checklist: {str(e)}', 'error')
    
    return redirect(url_for('index'))

@app.route('/acknowledge/<token>')
def acknowledge(token):
    conn = sqlite3.connect('fixed_alerts.db')
    cursor = conn.cursor()
    cursor.execute("UPDATE scheduled_alerts SET acknowledged = 1 WHERE acknowledgment_token = ?", (token,))
    success = cursor.rowcount > 0
    conn.commit()
    conn.close()
    
    if success:
        return """
        <!DOCTYPE html>
        <html>
        <head><title>Acknowledgment Success</title></head>
        <body style="font-family: Arial, sans-serif; text-align: center; padding: 50px; background-color: #f5f5f5;">
            <div style="max-width: 500px; margin: 0 auto; background: white; padding: 30px; border-radius: 8px; box-shadow: 0 2px 10px rgba(0,0,0,0.1);">
                <h2 style="color: #28a745;">✅ Acknowledgment Successful!</h2>
                <p>Thank you for acknowledging receipt of this checklist.</p>
            </div>
        </body>
        </html>
        """
    else:
        return """
        <!DOCTYPE html>
        <html>
        <head><title>Acknowledgment Failed</title></head>
        <body style="font-family: Arial, sans-serif; text-align: center; padding: 50px; background-color: #f5f5f5;">
            <div style="max-width: 500px; margin: 0 auto; background: white; padding: 30px; border-radius: 8px; box-shadow: 0 2px 10px rgba(0,0,0,0.1);">
                <h2 style="color: #dc3545;">❌ Acknowledgment Failed</h2>
                <p>This acknowledgment link is invalid or has already been used.</p>
            </div>
        </body>
        </html>
        """

if __name__ == '__main__':
    init_db()
    print("🔧 FIXED ALERTS SYSTEM STARTING")
    print("=" * 60)
    print("📱 Dashboard: http://localhost:8080")
    print("📧 Features: Scheduling, Acknowledgment, Real-time Display, Email Sending")
    print("⏰ Scheduler: Running every minute to process alerts")
    print("🛠️ Fixes: Proper field mapping, correct database schema, error handling")
    print("=" * 60)
    
    # Start scheduler in background thread
    scheduler_thread = threading.Thread(target=run_scheduler, daemon=True)
    scheduler_thread.start()
    
    app.run(host='0.0.0.0', port=8080, debug=True)
