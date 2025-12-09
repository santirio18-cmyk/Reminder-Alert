#!/usr/bin/env python3
"""
Fix timezone issue for scheduled alerts
"""
import sqlite3
from datetime import datetime, timedelta

def main():
    conn = sqlite3.connect('alerts.db')
    cursor = conn.cursor()
    
    # Get current IST time
    ist_now = datetime.now()
    print(f"Current IST time: {ist_now}")
    
    # Convert to UTC for database
    utc_now = ist_now - timedelta(hours=5, minutes=30)
    print(f"Current UTC time: {utc_now}")
    
    # Update the alert that should have been sent (add 30 minutes to current time)
    new_scheduled_time = utc_now + timedelta(minutes=30)
    new_scheduled_str = new_scheduled_time.strftime('%Y-%m-%d %H:%M')
    
    print(f"\nUpdating alert to be sent at: {new_scheduled_str} UTC")
    print(f"Which is: {new_scheduled_time + timedelta(hours=5, minutes=30)} IST")
    
    # Update the first alert (Monthly Compliance Audit) to be sent in 30 minutes
    cursor.execute("""
        UPDATE alert_history 
        SET scheduled_for = ? 
        WHERE id = 23
    """, (new_scheduled_str,))
    
    conn.commit()
    print("Alert updated successfully!")
    
    # Check updated alerts
    cursor.execute("""
        SELECT ah.id, p.name, c.title, ah.scheduled_for, ah.email_sent, ah.email_status
        FROM alert_history ah
        INNER JOIN pocs p ON ah.poc_id = p.id
        INNER JOIN checklists c ON ah.checklist_id = c.id
        WHERE ah.is_scheduled = 1
        ORDER BY ah.scheduled_for
    """)
    
    alerts = cursor.fetchall()
    print(f"\nUpdated alerts:")
    for alert in alerts:
        alert_id, poc_name, checklist_title, scheduled_for, email_sent, email_status = alert
        ist_time = datetime.strptime(scheduled_for, '%Y-%m-%d %H:%M') + timedelta(hours=5, minutes=30)
        print(f"ID: {alert_id}, POC: {poc_name}, Checklist: {checklist_title}")
        print(f"  Scheduled for: {scheduled_for} UTC ({ist_time} IST)")
        print(f"  Email sent: {email_sent}, Status: {email_status}")
        print()
    
    conn.close()

if __name__ == "__main__":
    main()


