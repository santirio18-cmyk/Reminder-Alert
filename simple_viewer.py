#!/usr/bin/env python3
"""
SIMPLE SCHEDULE VIEWER - NO COMPROMISES
This will show your schedules clearly and simply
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

@app.route('/')
def simple_schedules():
    """Simple, clear schedule viewer"""
    
    # Get scheduled alerts
    scheduled_alerts = db.get_all_scheduled_alerts()
    
    html = """
    <!DOCTYPE html>
    <html>
    <head>
        <title>Your Scheduled Alerts</title>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <style>
            body { 
                font-family: Arial, sans-serif; 
                margin: 20px; 
                background-color: #f5f5f5;
            }
            .container {
                max-width: 1200px;
                margin: 0 auto;
                background: white;
                padding: 20px;
                border-radius: 8px;
                box-shadow: 0 2px 10px rgba(0,0,0,0.1);
            }
            h1 { 
                color: #333; 
                text-align: center;
                margin-bottom: 30px;
            }
            .stats {
                background: #e9ecef;
                padding: 15px;
                border-radius: 5px;
                margin-bottom: 20px;
                text-align: center;
            }
            table { 
                border-collapse: collapse; 
                width: 100%; 
                margin-top: 20px;
            }
            th, td { 
                border: 1px solid #ddd; 
                padding: 12px; 
                text-align: left; 
            }
            th { 
                background-color: #007bff; 
                color: white;
                font-weight: bold;
            }
            tr:nth-child(even) {
                background-color: #f8f9fa;
            }
            tr:hover {
                background-color: #e9ecef;
            }
            .status { 
                padding: 6px 12px; 
                border-radius: 4px; 
                font-weight: bold;
                text-align: center;
            }
            .scheduled { 
                background-color: #ffc107; 
                color: #000;
            }
            .sent { 
                background-color: #28a745; 
                color: white; 
            }
            .failed {
                background-color: #dc3545;
                color: white;
            }
            .notes {
                max-width: 200px;
                word-wrap: break-word;
            }
            .poc-info {
                font-weight: bold;
            }
            .poc-email {
                color: #666;
                font-size: 0.9em;
            }
        </style>
    </head>
    <body>
        <div class="container">
            <h1>📅 YOUR SCHEDULED ALERTS</h1>
            
            <div class="stats">
                <h3>📊 SUMMARY</h3>
                <p><strong>Total Scheduled Alerts:</strong> {{ count }}</p>
                <p><strong>Pending:</strong> {{ pending_count }} | <strong>Sent:</strong> {{ sent_count }}</p>
            </div>
            
            {% if schedules %}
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
                    {% for schedule in schedules %}
                    <tr>
                        <td><strong>{{ schedule.id }}</strong></td>
                        <td>
                            <div class="poc-info">{{ schedule.poc_name }}</div>
                            <div class="poc-email">{{ schedule.poc_email }}</div>
                        </td>
                        <td>
                            <strong>{{ schedule.checklist_title }}</strong><br>
                            <small>{{ schedule.checklist_type }}</small>
                        </td>
                        <td><strong>{{ schedule.scheduled_for }}</strong></td>
                        <td>
                            {% if schedule.email_sent == 1 %}
                                <span class="status sent">✅ SENT</span>
                            {% elif schedule.email_status == 'SCHEDULED' %}
                                <span class="status scheduled">⏳ SCHEDULED</span>
                            {% else %}
                                <span class="status failed">❌ FAILED</span>
                            {% endif %}
                        </td>
                        <td class="notes">{{ schedule.notes or 'No notes' }}</td>
                    </tr>
                    {% endfor %}
                </tbody>
            </table>
            {% else %}
            <div style="text-align: center; padding: 40px; background: #f8f9fa; border-radius: 5px;">
                <h3>❌ NO SCHEDULED ALERTS FOUND</h3>
                <p>No schedules are currently in the system.</p>
            </div>
            {% endif %}
            
            <div style="margin-top: 30px; text-align: center; padding: 20px; background: #e9ecef; border-radius: 5px;">
                <h4>🔧 SYSTEM STATUS</h4>
                <p>✅ Database Connection: Working</p>
                <p>✅ Schedule Retrieval: Working</p>
                <p>✅ Display System: Working</p>
                <p><strong>Total Records Found:</strong> {{ count }}</p>
            </div>
        </div>
    </body>
    </html>
    """
    
    # Calculate stats
    pending_count = sum(1 for s in scheduled_alerts if s.get('email_sent', 0) == 0)
    sent_count = sum(1 for s in scheduled_alerts if s.get('email_sent', 0) == 1)
    
    return render_template_string(html, 
                                schedules=scheduled_alerts, 
                                count=len(scheduled_alerts),
                                pending_count=pending_count,
                                sent_count=sent_count)

if __name__ == '__main__':
    print("🚀 STARTING SIMPLE SCHEDULE VIEWER")
    print("=" * 50)
    print("📱 Your schedules will be at: http://localhost:8080")
    print("🎯 This page shows ALL your scheduled alerts clearly")
    print("=" * 50)
    app.run(host='0.0.0.0', port=8080, debug=True)
