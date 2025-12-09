#!/usr/bin/env python3
"""
Check acknowledgment tokens and status
"""
import sqlite3
from database import Database

def main():
    db = Database()
    
    # Check all alerts with acknowledgment tokens
    conn = sqlite3.connect('alerts.db')
    cursor = conn.cursor()
    
    cursor.execute("""
        SELECT ah.id, ah.acknowledgment_token, ah.acknowledged, ah.acknowledged_at, 
               p.name, c.title
        FROM alert_history ah
        INNER JOIN pocs p ON ah.poc_id = p.id
        INNER JOIN checklists c ON ah.checklist_id = c.id
        WHERE ah.acknowledgment_token IS NOT NULL
        ORDER BY ah.id DESC
    """)
    
    alerts = cursor.fetchall()
    print(f"Found {len(alerts)} alerts with acknowledgment tokens:")
    
    for alert in alerts:
        alert_id, token, acknowledged, acknowledged_at, poc_name, checklist_title = alert
        print(f"\nAlert ID: {alert_id}")
        print(f"POC: {poc_name}")
        print(f"Checklist: {checklist_title}")
        print(f"Token: {token}")
        print(f"Acknowledged: {acknowledged}")
        print(f"Acknowledged At: {acknowledged_at}")
        
        if token:
            print(f"Acknowledgment URL: http://localhost:3000/acknowledge/{token}")
    
    conn.close()

if __name__ == "__main__":
    main()


