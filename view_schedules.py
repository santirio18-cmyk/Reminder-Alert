#!/usr/bin/env python3
"""
INSTANT SCHEDULE VIEWER - Command Line
Shows your schedules immediately without any web interface
"""

from database import Database
from datetime import datetime

def show_schedules():
    """Show all scheduled alerts in a clear format"""
    
    print("=" * 80)
    print("📅 YOUR SCHEDULED ALERTS - INSTANT VIEW")
    print("=" * 80)
    
    db = Database()
    scheduled_alerts = db.get_all_scheduled_alerts()
    
    if not scheduled_alerts:
        print("❌ NO SCHEDULED ALERTS FOUND")
        return
    
    # Calculate stats
    total = len(scheduled_alerts)
    pending = sum(1 for s in scheduled_alerts if s.get('email_sent', 0) == 0)
    sent = sum(1 for s in scheduled_alerts if s.get('email_sent', 0) == 1)
    
    print(f"📊 SUMMARY: {total} total | {pending} pending | {sent} sent")
    print("-" * 80)
    
    for i, alert in enumerate(scheduled_alerts, 1):
        # Status
        if alert.get('email_sent', 0) == 1:
            status = "✅ SENT"
        elif alert.get('email_status') == 'SCHEDULED':
            status = "⏳ SCHEDULED"
        else:
            status = "❌ FAILED"
        
        # Format output
        print(f"{i:2d}. ID: {alert['id']:2d} | {status:12s} | {alert['poc_name']:10s} | {alert['checklist_title']:25s}")
        print(f"    📅 {alert['scheduled_for']:19s} | 📝 {alert['notes'] or 'No notes'}")
        print(f"    📧 {alert['poc_email']}")
        print()
    
    print("=" * 80)
    print("🌐 WEB VIEWER: http://localhost:8080")
    print("=" * 80)

if __name__ == "__main__":
    show_schedules()


