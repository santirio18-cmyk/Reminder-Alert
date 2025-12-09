#!/usr/bin/env python3
"""
Set alert to be sent immediately
"""
import sqlite3
from datetime import datetime, timedelta

def main():
    conn = sqlite3.connect('alerts.db')
    cursor = conn.cursor()
    
    # Get current UTC time and set alert to be sent 1 minute ago
    utc_now = datetime.now() - timedelta(hours=5, minutes=30)  # Convert IST to UTC
    past_time = utc_now - timedelta(minutes=1)
    past_time_str = past_time.strftime('%Y-%m-%d %H:%M')
    
    print(f"Setting alert to be sent at: {past_time_str} UTC")
    print(f"Which is: {past_time + timedelta(hours=5, minutes=30)} IST")
    
    # Update the alert to be sent immediately
    cursor.execute("""
        UPDATE alert_history 
        SET scheduled_for = ? 
        WHERE id = 23 AND is_scheduled = 1
    """, (past_time_str,))
    
    conn.commit()
    print("Alert updated to be sent immediately!")
    
    # Check if it's now ready
    cursor.execute("""
        SELECT COUNT(*) FROM alert_history 
        WHERE is_scheduled = 1 AND email_sent = 0 AND scheduled_for <= datetime('now')
    """)
    
    ready_count = cursor.fetchone()[0]
    print(f"Alerts ready to be sent: {ready_count}")
    
    conn.close()

if __name__ == "__main__":
    main()


