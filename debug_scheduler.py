#!/usr/bin/env python3
"""
Debug script to check database datetime issues
"""
import sqlite3
from datetime import datetime

def main():
    conn = sqlite3.connect('alerts.db')
    cursor = conn.cursor()
    
    # Check current database time
    cursor.execute("SELECT datetime('now')")
    db_time = cursor.fetchone()[0]
    print(f"Database current time: {db_time}")
    
    # Check scheduled alerts
    cursor.execute("""
        SELECT ah.id, p.name, c.title, ah.scheduled_for, ah.email_sent, ah.email_status
        FROM alert_history ah
        INNER JOIN pocs p ON ah.poc_id = p.id
        INNER JOIN checklists c ON ah.checklist_id = c.id
        WHERE ah.is_scheduled = 1
        ORDER BY ah.scheduled_for
    """)
    
    alerts = cursor.fetchall()
    print(f"\nFound {len(alerts)} scheduled alerts:")
    
    for alert in alerts:
        alert_id, poc_name, checklist_title, scheduled_for, email_sent, email_status = alert
        print(f"ID: {alert_id}, POC: {poc_name}, Checklist: {checklist_title}")
        print(f"  Scheduled for: {scheduled_for}")
        print(f"  Email sent: {email_sent}, Status: {email_status}")
        
        # Check if it should be ready
        if scheduled_for <= db_time:
            print(f"  ✅ Should be ready to send (scheduled time <= current time)")
        else:
            print(f"  ⏳ Not ready yet (scheduled time > current time)")
        print()
    
    # Test the query that scheduler uses
    cursor.execute("""
        SELECT ah.*, p.name as poc_name, p.email as poc_email, c.title as checklist_title
        FROM alert_history ah
        INNER JOIN pocs p ON ah.poc_id = p.id
        INNER JOIN checklists c ON ah.checklist_id = c.id
        WHERE ah.is_scheduled = 1 AND ah.email_sent = 0 AND ah.scheduled_for <= datetime('now')
        ORDER BY ah.scheduled_for ASC
    """)
    
    ready_alerts = cursor.fetchall()
    print(f"Scheduler query found {len(ready_alerts)} ready alerts")
    
    conn.close()

if __name__ == "__main__":
    main()


