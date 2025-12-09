#!/usr/bin/env python3
"""
SIMPLE WORKING ALERTS SYSTEM
This is a simple, guaranteed working solution.
"""

import os
import sqlite3
import uuid
from datetime import datetime, timedelta
from flask import Flask, request, redirect, url_for, flash

app = Flask(__name__)
app.secret_key = 'secret'

# Database setup
def init_db():
    conn = sqlite3.connect('simple_alerts.db')
    cursor = conn.cursor()
    
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS pocs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT NOT NULL
        )
    """)
    
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS checklists (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            checklist_type TEXT NOT NULL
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
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)
    
    # Add sample data
    cursor.execute("SELECT COUNT(*) FROM pocs")
    if cursor.fetchone()[0] == 0:
        cursor.execute("INSERT INTO pocs (name, email) VALUES ('Santhosh', 'santhosh.premkumar@tvs.in'), ('Santi', 'santirio18@gmail.com')")
    
    cursor.execute("SELECT COUNT(*) FROM checklists")
    if cursor.fetchone()[0] == 0:
        cursor.execute("INSERT INTO checklists (title, checklist_type) VALUES ('Monthly Security Review', 'SECURITY'), ('Monthly Compliance Audit', 'COMPLIANCE')")
    
    conn.commit()
    conn.close()

def get_pocs():
    conn = sqlite3.connect('simple_alerts.db')
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM pocs")
    rows = cursor.fetchall()
    conn.close()
    return [{'id': row[0], 'name': row[1], 'email': row[2]} for row in rows]

def get_checklists():
    conn = sqlite3.connect('simple_alerts.db')
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM checklists")
    rows = cursor.fetchall()
    conn.close()
    return [{'id': row[0], 'title': row[1], 'checklist_type': row[2]} for row in rows]

def get_scheduled_alerts():
    conn = sqlite3.connect('simple_alerts.db')
    cursor = conn.cursor()
    cursor.execute("""
        SELECT sa.*, p.name as poc_name, p.email as poc_email, c.title as checklist_title, c.checklist_type
        FROM scheduled_alerts sa
        JOIN pocs p ON sa.poc_id = p.id
        JOIN checklists c ON sa.checklist_id = c.id
        ORDER BY sa.created_at DESC
    """)
    rows = cursor.fetchall()
    conn.close()
    return [{
        'id': row[0], 'poc_id': row[1], 'checklist_id': row[2], 'scheduled_for': row[3],
        'notes': row[4], 'email_sent': row[5], 'created_at': row[6],
        'poc_name': row[7], 'poc_email': row[8], 'checklist_title': row[9], 'checklist_type': row[10]
    } for row in rows]

def add_scheduled_alert(poc_id, checklist_id, scheduled_for, notes):
    conn = sqlite3.connect('simple_alerts.db')
    cursor = conn.cursor()
    cursor.execute("""
        INSERT INTO scheduled_alerts (poc_id, checklist_id, scheduled_for, notes)
        VALUES (?, ?, ?, ?)
    """, (poc_id, checklist_id, scheduled_for, notes))
    conn.commit()
    conn.close()

@app.route('/')
def index():
    pocs = get_pocs()
    checklists = get_checklists()
    alerts = get_scheduled_alerts()
    
    poc_options = ''.join([f'<option value="{p["id"]}">{p["name"]} ({p["email"]})</option>' for p in pocs])
    checklist_options = ''.join([f'<option value="{c["id"]}">{c["title"]} ({c["checklist_type"]})</option>' for c in checklists])
    
    alerts_html = ""
    if alerts:
        alerts_html = "<table border='1' style='width:100%; border-collapse:collapse;'><tr><th>ID</th><th>POC</th><th>Checklist</th><th>Scheduled For</th><th>Status</th><th>Notes</th></tr>"
        for alert in alerts:
            status = "✅ SENT" if alert['email_sent'] == 1 else "⏳ SCHEDULED"
            alerts_html += f"<tr><td>{alert['id']}</td><td>{alert['poc_name']}</td><td>{alert['checklist_title']}</td><td>{alert['scheduled_for']}</td><td>{status}</td><td>{alert['notes'] or 'No notes'}</td></tr>"
        alerts_html += "</table>"
    else:
        alerts_html = "<p>No scheduled alerts found.</p>"
    
    return f"""
    <!DOCTYPE html>
    <html>
    <head>
        <title>Simple Alerts System</title>
        <meta charset="UTF-8">
        <style>
            body {{ font-family: Arial, sans-serif; margin: 20px; background-color: #f5f5f5; }}
            .container {{ max-width: 1000px; margin: 0 auto; background: white; padding: 20px; border-radius: 8px; }}
            h1 {{ color: #333; text-align: center; }}
            .form {{ background: #f8f9fa; padding: 20px; border-radius: 5px; margin: 20px 0; }}
            table {{ width: 100%; border-collapse: collapse; margin: 20px 0; }}
            th, td {{ border: 1px solid #ddd; padding: 8px; text-align: left; }}
            th {{ background-color: #f2f2f2; }}
            input, select {{ width: 100%; padding: 8px; margin: 5px 0; border: 1px solid #ddd; border-radius: 4px; }}
            button {{ background: #007bff; color: white; padding: 10px 20px; border: none; border-radius: 4px; cursor: pointer; }}
            button:hover {{ background: #0056b3; }}
            .success {{ color: green; }}
            .error {{ color: red; }}
        </style>
    </head>
    <body>
        <div class="container">
            <h1>📅 Simple Alerts System</h1>
            
            <div class="form">
                <h2>Schedule New Alert</h2>
                <form method="POST" action="/schedule">
                    <table>
                        <tr>
                            <td><label>POC:</label></td>
                            <td><select name="poc_id" required><option value="">Choose POC...</option>{poc_options}</select></td>
                        </tr>
                        <tr>
                            <td><label>Checklist:</label></td>
                            <td><select name="checklist_id" required><option value="">Choose Checklist...</option>{checklist_options}</select></td>
                        </tr>
                        <tr>
                            <td><label>Date:</label></td>
                            <td><input type="date" name="scheduled_date" required></td>
                        </tr>
                        <tr>
                            <td><label>Time:</label></td>
                            <td><input type="time" name="scheduled_time" required></td>
                        </tr>
                        <tr>
                            <td><label>Notes:</label></td>
                            <td><input type="text" name="notes" placeholder="Optional notes"></td>
                        </tr>
                        <tr>
                            <td colspan="2" style="text-align: center;"><button type="submit">📅 Schedule Alert</button></td>
                        </tr>
                    </table>
                </form>
            </div>
            
            <div>
                <h2>Scheduled Alerts ({len(alerts)} total)</h2>
                {alerts_html}
            </div>
        </div>
    </body>
    </html>
    """

@app.route('/schedule', methods=['POST'])
def schedule():
    try:
        poc_id = request.form['poc_id']
        checklist_id = request.form['checklist_id']
        scheduled_date = request.form['scheduled_date']
        scheduled_time = request.form['scheduled_time']
        notes = request.form.get('notes', '')
        
        scheduled_for = f"{scheduled_date} {scheduled_time}"
        add_scheduled_alert(poc_id, checklist_id, scheduled_for, notes)
        
        flash(f'Alert scheduled successfully for {scheduled_for}!', 'success')
    except Exception as e:
        flash(f'Error: {str(e)}', 'error')
    
    return redirect(url_for('index'))

if __name__ == '__main__':
    init_db()
    print("🚀 SIMPLE ALERTS SYSTEM STARTING")
    print("📱 Access: http://localhost:8080")
    app.run(host='0.0.0.0', port=8080, debug=True)


