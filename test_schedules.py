#!/usr/bin/env python3
"""
Simple test page to show scheduled alerts directly
"""

from flask import Flask, render_template_string
from database import Database
import os

app = Flask(__name__)

# Load environment variables
from dotenv import load_dotenv
load_dotenv()

# Initialize database
db = Database()

@app.route('/test')
def test_schedules():
    """Simple test page showing scheduled alerts"""
    
    # Get scheduled alerts
    scheduled_alerts = db.get_all_scheduled_alerts()
    
    html = """
    <!DOCTYPE html>
    <html>
    <head>
        <title>Schedule Test</title>
        <style>
            body { font-family: Arial, sans-serif; margin: 20px; }
            table { border-collapse: collapse; width: 100%; }
            th, td { border: 1px solid #ddd; padding: 8px; text-align: left; }
            th { background-color: #f2f2f2; }
            .status { padding: 4px 8px; border-radius: 4px; }
            .scheduled { background-color: #ffc107; }
            .sent { background-color: #28a745; color: white; }
        </style>
    </head>
    <body>
        <h1>📅 SCHEDULED ALERTS TEST PAGE</h1>
        <p><strong>Total Schedules Found:</strong> {{ count }}</p>
        
        {% if schedules %}
        <table>
            <tr>
                <th>ID</th>
                <th>POC</th>
                <th>Checklist</th>
                <th>Scheduled For</th>
                <th>Status</th>
                <th>Notes</th>
            </tr>
            {% for schedule in schedules %}
            <tr>
                <td>{{ schedule.id }}</td>
                <td>{{ schedule.poc_name }}<br><small>{{ schedule.poc_email }}</small></td>
                <td>{{ schedule.checklist_title }}<br><small>{{ schedule.checklist_type }}</small></td>
                <td>{{ schedule.scheduled_for }}</td>
                <td>
                    {% if schedule.email_sent == 1 %}
                        <span class="status sent">SENT</span>
                    {% else %}
                        <span class="status scheduled">SCHEDULED</span>
                    {% endif %}
                </td>
                <td>{{ schedule.notes or 'No notes' }}</td>
            </tr>
            {% endfor %}
        </table>
        {% else %}
        <p><strong>❌ NO SCHEDULED ALERTS FOUND!</strong></p>
        {% endif %}
        
        <hr>
        <p><a href="/schedule">← Back to Schedule Page</a></p>
        <p><strong>Debug Info:</strong></p>
        <ul>
            <li>Database connection: ✅ Working</li>
            <li>Method called: get_all_scheduled_alerts()</li>
            <li>Results: {{ count }} schedules</li>
        </ul>
    </body>
    </html>
    """
    
    return render_template_string(html, schedules=scheduled_alerts, count=len(scheduled_alerts))

if __name__ == '__main__':
    print("🧪 Starting Schedule Test Server...")
    print("📱 Test URL: http://localhost:3001/test")
    print("📅 Main Schedule: http://localhost:3000/schedule")
    app.run(host='0.0.0.0', port=3001, debug=True)


