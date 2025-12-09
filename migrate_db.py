"""
Database migration script to add acknowledgment fields to existing alert_history table
"""
import sqlite3
import os

def migrate_database():
    """Add acknowledgment fields to existing alert_history table"""
    db_path = "alerts.db"
    
    if not os.path.exists(db_path):
        print("Database doesn't exist yet. No migration needed.")
        return
    
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    try:
        # Check if acknowledgment_token column exists
        cursor.execute("PRAGMA table_info(alert_history)")
        columns = [column[1] for column in cursor.fetchall()]
        
        if 'acknowledgment_token' not in columns:
            print("Adding acknowledgment_token column...")
            cursor.execute("ALTER TABLE alert_history ADD COLUMN acknowledgment_token TEXT")
        
        if 'acknowledged_at' not in columns:
            print("Adding acknowledged_at column...")
            cursor.execute("ALTER TABLE alert_history ADD COLUMN acknowledged_at TIMESTAMP")
        
        if 'scheduled_for' not in columns:
            print("Adding scheduled_for column...")
            cursor.execute("ALTER TABLE alert_history ADD COLUMN scheduled_for TIMESTAMP")
        
        if 'is_scheduled' not in columns:
            print("Adding is_scheduled column...")
            cursor.execute("ALTER TABLE alert_history ADD COLUMN is_scheduled INTEGER DEFAULT 0")
        
        conn.commit()
        print("Database migration completed successfully!")
        
    except Exception as e:
        print(f"Migration error: {e}")
        conn.rollback()
    finally:
        conn.close()

if __name__ == "__main__":
    migrate_database()
