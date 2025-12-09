"""
Database models and operations for the Alerts System
"""
import sqlite3
from datetime import datetime
from typing import List, Optional, Dict
import json


class Database:
    def __init__(self, db_path: str = "alerts.db"):
        self.db_path = db_path
        self.init_db()
    
    def get_connection(self):
        """Get database connection"""
        return sqlite3.connect(self.db_path)
    
    def init_db(self):
        """Initialize database tables"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        # Create POCs table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS pocs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                email TEXT NOT NULL UNIQUE,
                department TEXT,
                role TEXT,
                active INTEGER DEFAULT 1,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        
        # Create Checklists table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS checklists (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                description TEXT,
                checklist_type TEXT NOT NULL,
                frequency TEXT DEFAULT 'MONTHLY',
                active INTEGER DEFAULT 1,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        
        # Create Checklist Items table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS checklist_items (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                checklist_id INTEGER NOT NULL,
                item TEXT NOT NULL,
                description TEXT,
                mandatory INTEGER DEFAULT 1,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (checklist_id) REFERENCES checklists(id)
            )
        """)
        
        # Create POC-Checklist assignments table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS poc_checklists (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                poc_id INTEGER NOT NULL,
                checklist_id INTEGER NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (poc_id) REFERENCES pocs(id),
                FOREIGN KEY (checklist_id) REFERENCES checklists(id),
                UNIQUE(poc_id, checklist_id)
            )
        """)
        
        # Create Alert History table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS alert_history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                poc_id INTEGER NOT NULL,
                checklist_id INTEGER NOT NULL,
                sent_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                email_status TEXT DEFAULT 'PENDING',
                email_sent INTEGER DEFAULT 0,
                notes TEXT,
                acknowledgment_token TEXT UNIQUE,
                acknowledged_at TIMESTAMP,
                acknowledged INTEGER DEFAULT 0,
                scheduled_for TIMESTAMP,
                is_scheduled INTEGER DEFAULT 0,
                FOREIGN KEY (poc_id) REFERENCES pocs(id),
                FOREIGN KEY (checklist_id) REFERENCES checklists(id)
            )
        """)
        
        conn.commit()
        conn.close()
    
    # POC Operations
    def add_poc(self, name: str, email: str, department: str = None, role: str = None) -> int:
        """Add a new POC"""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute("""
            INSERT INTO pocs (name, email, department, role)
            VALUES (?, ?, ?, ?)
        """, (name, email, department, role))
        poc_id = cursor.lastrowid
        conn.commit()
        conn.close()
        return poc_id
    
    def get_poc(self, poc_id: int) -> Optional[Dict]:
        """Get POC by ID"""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM pocs WHERE id = ?", (poc_id,))
        row = cursor.fetchone()
        conn.close()
        
        if row:
            return {
                'id': row[0],
                'name': row[1],
                'email': row[2],
                'department': row[3],
                'role': row[4],
                'active': row[5],
                'created_at': row[6]
            }
        return None
    
    def get_all_pocs(self, active_only: bool = True) -> List[Dict]:
        """Get all POCs"""
        conn = self.get_connection()
        cursor = conn.cursor()
        query = "SELECT * FROM pocs"
        if active_only:
            query += " WHERE active = 1"
        cursor.execute(query)
        rows = cursor.fetchall()
        conn.close()
        
        return [{
            'id': row[0],
            'name': row[1],
            'email': row[2],
            'department': row[3],
            'role': row[4],
            'active': row[5],
            'created_at': row[6]
        } for row in rows]
    
    # Checklist Operations
    def add_checklist(self, title: str, description: str = None, 
                      checklist_type: str = "MONTHLY", frequency: str = "MONTHLY") -> int:
        """Add a new checklist"""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute("""
            INSERT INTO checklists (title, description, checklist_type, frequency)
            VALUES (?, ?, ?, ?)
        """, (title, description, checklist_type, frequency))
        checklist_id = cursor.lastrowid
        conn.commit()
        conn.close()
        return checklist_id
    
    def get_checklist(self, checklist_id: int) -> Optional[Dict]:
        """Get checklist by ID with items"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        # Get checklist
        cursor.execute("SELECT * FROM checklists WHERE id = ?", (checklist_id,))
        checklist_row = cursor.fetchone()
        
        if not checklist_row:
            return None
        
        # Get checklist items
        cursor.execute("SELECT * FROM checklist_items WHERE checklist_id = ?", (checklist_id,))
        items = cursor.fetchall()
        
        conn.close()
        
        return {
            'id': checklist_row[0],
            'title': checklist_row[1],
            'description': checklist_row[2],
            'checklist_type': checklist_row[3],
            'frequency': checklist_row[4],
            'active': checklist_row[5],
            'created_at': checklist_row[6],
            'items': [{
                'id': item[0],
                'checklist_id': item[1],
                'item': item[2],
                'description': item[3],
                'mandatory': item[4],
                'created_at': item[5]
            } for item in items]
        }
    
    def get_all_checklists(self, active_only: bool = True) -> List[Dict]:
        """Get all checklists"""
        conn = self.get_connection()
        cursor = conn.cursor()
        query = "SELECT * FROM checklists"
        if active_only:
            query += " WHERE active = 1"
        cursor.execute(query)
        rows = cursor.fetchall()
        conn.close()
        
        return [{
            'id': row[0],
            'title': row[1],
            'description': row[2],
            'checklist_type': row[3],
            'frequency': row[4],
            'active': row[5],
            'created_at': row[6]
        } for row in rows]
    
    def add_checklist_item(self, checklist_id: int, item: str, 
                          description: str = None, mandatory: bool = True) -> int:
        """Add item to a checklist"""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute("""
            INSERT INTO checklist_items (checklist_id, item, description, mandatory)
            VALUES (?, ?, ?, ?)
        """, (checklist_id, item, description, 1 if mandatory else 0))
        item_id = cursor.lastrowid
        conn.commit()
        conn.close()
        return item_id
    
    # POC-Checklist Assignment Operations
    def assign_checklist_to_poc(self, poc_id: int, checklist_id: int) -> bool:
        """Assign a checklist to a POC"""
        conn = self.get_connection()
        cursor = conn.cursor()
        try:
            cursor.execute("""
                INSERT INTO poc_checklists (poc_id, checklist_id)
                VALUES (?, ?)
            """, (poc_id, checklist_id))
            conn.commit()
            conn.close()
            return True
        except sqlite3.IntegrityError:
            conn.close()
            return False
    
    def get_poc_checklists(self, poc_id: int) -> List[Dict]:
        """Get all checklists assigned to a POC"""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute("""
            SELECT c.* FROM checklists c
            INNER JOIN poc_checklists pc ON c.id = pc.checklist_id
            WHERE pc.poc_id = ? AND c.active = 1
        """, (poc_id,))
        rows = cursor.fetchall()
        conn.close()
        
        checklists = []
        for row in rows:
            checklist = self.get_checklist(row[0])
            if checklist:
                checklists.append(checklist)
        
        return checklists
    
    # Alert History Operations
    def log_alert(self, poc_id: int, checklist_id: int, email_sent: bool = False, 
                  email_status: str = "PENDING", notes: str = None, acknowledgment_token: str = None,
                  scheduled_for: str = None, is_scheduled: bool = False) -> int:
        """Log an alert in history"""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute("""
            INSERT INTO alert_history (poc_id, checklist_id, email_sent, email_status, notes, acknowledgment_token, scheduled_for, is_scheduled)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """, (poc_id, checklist_id, 1 if email_sent else 0, email_status, notes, acknowledgment_token, scheduled_for, 1 if is_scheduled else 0))
        alert_id = cursor.lastrowid
        conn.commit()
        conn.close()
        return alert_id
    
    def schedule_alert(self, poc_id: int, checklist_id: int, scheduled_for: str, notes: str = None) -> int:
        """Schedule an alert for a specific date/time with duplicate prevention"""
        # Convert IST time to UTC for storage
        from datetime import datetime, timedelta
        try:
            # Parse the scheduled time (assumed to be IST)
            ist_time = datetime.strptime(scheduled_for, '%Y-%m-%d %H:%M')
            # Convert to UTC by subtracting 5:30
            utc_time = ist_time - timedelta(hours=5, minutes=30)
            scheduled_for_utc = utc_time.strftime('%Y-%m-%d %H:%M:%S')
        except:
            # If parsing fails, use the original string
            scheduled_for_utc = scheduled_for
        
        conn = self.get_connection()
        cursor = conn.cursor()
        
        try:
            # Try to create new alert
            cursor.execute("""
                INSERT INTO alert_history (poc_id, checklist_id, email_sent, email_status, notes, scheduled_for, is_scheduled)
                VALUES (?, ?, 0, 'SCHEDULED', ?, ?, 1)
            """, (poc_id, checklist_id, notes, scheduled_for_utc))
            alert_id = cursor.lastrowid
            conn.commit()
            conn.close()
            return alert_id
            
        except Exception as e:
            # If unique constraint violation, find and return existing alert
            if "UNIQUE constraint failed" in str(e) or "unique_scheduled_alert" in str(e):
                cursor.execute("""
                    SELECT id FROM alert_history 
                    WHERE poc_id = ? AND checklist_id = ? AND scheduled_for = ? AND is_scheduled = 1
                """, (poc_id, checklist_id, scheduled_for_utc))
                existing_alert = cursor.fetchone()
                conn.close()
                if existing_alert:
                    return existing_alert[0]
            # Re-raise other exceptions
            conn.close()
            raise e
    
    def has_pending_alert(self, poc_id: int, checklist_id: int) -> bool:
        """Check if there is an unsent scheduled alert for the same POC and checklist"""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute("""
            SELECT 1 FROM alert_history
            WHERE poc_id = ? AND checklist_id = ? AND is_scheduled = 1 AND email_sent = 0
            LIMIT 1
        """, (poc_id, checklist_id))
        exists = cursor.fetchone() is not None
        conn.close()
        return exists

    def get_scheduled_alerts(self) -> List[Dict]:
        """Get all scheduled alerts that are ready to be sent"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        # Convert current IST time to UTC for comparison
        from datetime import datetime, timedelta
        now_ist = datetime.now()
        now_utc = now_ist - timedelta(hours=5, minutes=30)
        now_utc_str = now_utc.strftime('%Y-%m-%d %H:%M:%S')
        
        cursor.execute("""
            SELECT ah.*, p.name as poc_name, p.email as poc_email, c.title as checklist_title
            FROM alert_history ah
            INNER JOIN pocs p ON ah.poc_id = p.id
            INNER JOIN checklists c ON ah.checklist_id = c.id
            WHERE ah.is_scheduled = 1 AND ah.email_sent = 0 AND ah.scheduled_for <= ?
            ORDER BY ah.scheduled_for ASC
        """, (now_utc_str,))
        rows = cursor.fetchall()
        conn.close()
        
        def convert_utc_to_ist(utc_time_str):
            """Convert UTC time string to IST (UTC+5:30)"""
            if not utc_time_str:
                return None
            try:
                # Parse UTC time
                utc_time = datetime.strptime(utc_time_str, '%Y-%m-%d %H:%M:%S')
                # Add 5 hours 30 minutes to convert to IST
                ist_time = utc_time + timedelta(hours=5, minutes=30)
                return ist_time.strftime('%Y-%m-%d %H:%M:%S')
            except:
                return utc_time_str
        
        return [{
            'id': row[0],
            'poc_id': row[1],
            'checklist_id': row[2],
            'sent_at': convert_utc_to_ist(row[3]),
            'email_status': row[4],
            'email_sent': row[5],
            'notes': row[6],
            'acknowledgment_token': row[7],
            'acknowledged_at': convert_utc_to_ist(row[8]),
            'acknowledged': row[9],
            'scheduled_for': convert_utc_to_ist(row[10]),
            'is_scheduled': row[11],
            'poc_name': row[12],
            'poc_email': row[13],
            'checklist_title': row[14]
        } for row in rows]
    
    def get_all_scheduled_alerts(self) -> List[Dict]:
        """Get all scheduled alerts (including future ones)"""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute("""
            SELECT ah.*, p.name as poc_name, p.email as poc_email, c.title as checklist_title, c.checklist_type
            FROM alert_history ah
            INNER JOIN pocs p ON ah.poc_id = p.id
            INNER JOIN checklists c ON ah.checklist_id = c.id
            WHERE ah.is_scheduled = 1
            ORDER BY ah.scheduled_for DESC
        """)
        rows = cursor.fetchall()
        conn.close()
        
        from datetime import datetime, timedelta
        
        def convert_utc_to_ist(utc_time_str):
            """Convert UTC time string to IST (UTC+5:30)"""
            if not utc_time_str:
                return None
            try:
                # Parse UTC time
                utc_time = datetime.strptime(utc_time_str, '%Y-%m-%d %H:%M:%S')
                # Add 5 hours 30 minutes to convert to IST
                ist_time = utc_time + timedelta(hours=5, minutes=30)
                return ist_time.strftime('%Y-%m-%d %H:%M:%S')
            except:
                return utc_time_str
        
        return [{
            'id': row[0],
            'poc_id': row[1],
            'checklist_id': row[2],
            'sent_at': convert_utc_to_ist(row[3]),
            'email_status': row[4],
            'email_sent': row[5],
            'notes': row[6],
            'acknowledgment_token': row[7],
            'acknowledged_at': convert_utc_to_ist(row[8]),
            'acknowledged': row[9],
            'scheduled_for': convert_utc_to_ist(row[10]),
            'is_scheduled': row[11],
            'poc_name': row[12],
            'poc_email': row[13],
            'checklist_title': row[14],
            'checklist_type': row[15]
        } for row in rows]
    
    def acknowledge_alert(self, token: str) -> bool:
        """Mark alert as acknowledged using token"""
        conn = self.get_connection()
        cursor = conn.cursor()
        try:
            cursor.execute("""
                UPDATE alert_history 
                SET acknowledged = 1, acknowledged_at = CURRENT_TIMESTAMP 
                WHERE acknowledgment_token = ? AND acknowledged = 0
            """, (token,))
            success = cursor.rowcount > 0
            conn.commit()
            conn.close()
            return success
        except Exception as e:
            conn.close()
            return False
    
    def clear_alerts(self, scope: str = 'pending') -> int:
        """Clear scheduled alerts based on scope (pending, future, all)"""
        from datetime import datetime, timedelta
        conn = self.get_connection()
        cursor = conn.cursor()
        deleted = 0
        try:
            if scope == 'pending':
                cursor.execute("DELETE FROM alert_history WHERE is_scheduled = 1 AND email_sent = 0")
            elif scope == 'future':
                now_ist = datetime.now()
                now_utc = now_ist - timedelta(hours=5, minutes=30)
                now_utc_str = now_utc.strftime('%Y-%m-%d %H:%M:%S')
                cursor.execute("""
                    DELETE FROM alert_history
                    WHERE is_scheduled = 1 AND email_sent = 0 AND scheduled_for >= ?
                """, (now_utc_str,))
            elif scope == 'all':
                cursor.execute("DELETE FROM alert_history WHERE is_scheduled = 1")
            else:
                conn.close()
                raise ValueError("Invalid scope. Use 'pending', 'future', or 'all'.")
            deleted = cursor.rowcount
            conn.commit()
            conn.close()
            return deleted
        except Exception as e:
            conn.close()
            raise e

    def update_alert_status(self, alert_id: int, email_sent: bool, email_status: str, acknowledgment_token: str = None) -> bool:
        """Update an existing alert's status"""
        conn = self.get_connection()
        cursor = conn.cursor()
        try:
            cursor.execute("""
                UPDATE alert_history 
                SET email_sent = ?, email_status = ?, sent_at = CURRENT_TIMESTAMP,
                    acknowledgment_token = ?
                WHERE id = ?
            """, (1 if email_sent else 0, email_status, acknowledgment_token, alert_id))
            success = cursor.rowcount > 0
            conn.commit()
            conn.close()
            return success
        except Exception as e:
            conn.close()
            return False
    
    def delete_scheduled_alert(self, alert_id: int) -> bool:
        """Delete a scheduled alert"""
        conn = self.get_connection()
        cursor = conn.cursor()
        try:
            cursor.execute("DELETE FROM alert_history WHERE id = ? AND is_scheduled = 1", (alert_id,))
            success = cursor.rowcount > 0
            conn.commit()
            conn.close()
            return success
        except Exception as e:
            conn.close()
            return False
    
    def update_scheduled_alert(self, alert_id: int, scheduled_for: str, notes: str = None) -> bool:
        """Update a scheduled alert's time and notes"""
        conn = self.get_connection()
        cursor = conn.cursor()
        try:
            cursor.execute("""
                UPDATE alert_history 
                SET scheduled_for = ?, notes = ?
                WHERE id = ? AND is_scheduled = 1 AND email_sent = 0
            """, (scheduled_for, notes, alert_id))
            success = cursor.rowcount > 0
            conn.commit()
            conn.close()
            return success
        except Exception as e:
            conn.close()
            return False
    
    def get_alert_by_token(self, token: str) -> Dict:
        """Get alert details by acknowledgment token"""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute("""
            SELECT ah.*, p.name as poc_name, p.email as poc_email, c.title as checklist_title
            FROM alert_history ah
            INNER JOIN pocs p ON ah.poc_id = p.id
            INNER JOIN checklists c ON ah.checklist_id = c.id
            WHERE ah.acknowledgment_token = ?
        """, (token,))
        row = cursor.fetchone()
        conn.close()
        
        if row:
            return {
                'id': row[0],
                'poc_id': row[1],
                'checklist_id': row[2],
                'sent_at': row[3],
                'email_status': row[4],
                'email_sent': row[5],
                'notes': row[6],
                'acknowledgment_token': row[7],
                'acknowledged_at': row[8],
                'acknowledged': row[9],
                'poc_name': row[10],
                'poc_email': row[11],
                'checklist_title': row[12]
            }
        return None
    
    # Delete Operations
    def delete_poc(self, poc_id: int) -> bool:
        """Delete a POC and all related data"""
        conn = self.get_connection()
        cursor = conn.cursor()
        try:
            # Delete assignments first
            cursor.execute("DELETE FROM poc_checklists WHERE poc_id = ?", (poc_id,))
            # Delete alert history
            cursor.execute("DELETE FROM alert_history WHERE poc_id = ?", (poc_id,))
            # Delete POC
            cursor.execute("DELETE FROM pocs WHERE id = ?", (poc_id,))
            conn.commit()
            conn.close()
            return True
        except Exception as e:
            conn.close()
            return False
    
    def delete_checklist(self, checklist_id: int) -> bool:
        """Delete a checklist and all related data"""
        conn = self.get_connection()
        cursor = conn.cursor()
        try:
            # Delete assignments first
            cursor.execute("DELETE FROM poc_checklists WHERE checklist_id = ?", (checklist_id,))
            # Delete alert history
            cursor.execute("DELETE FROM alert_history WHERE checklist_id = ?", (checklist_id,))
            # Delete checklist items
            cursor.execute("DELETE FROM checklist_items WHERE checklist_id = ?", (checklist_id,))
            # Delete checklist
            cursor.execute("DELETE FROM checklists WHERE id = ?", (checklist_id,))
            conn.commit()
            conn.close()
            return True
        except Exception as e:
            conn.close()
            return False
    
    def delete_assignment(self, poc_id: int, checklist_id: int) -> bool:
        """Delete a specific assignment"""
        conn = self.get_connection()
        cursor = conn.cursor()
        try:
            cursor.execute("DELETE FROM poc_checklists WHERE poc_id = ? AND checklist_id = ?", 
                          (poc_id, checklist_id))
            conn.commit()
            conn.close()
            return True
        except Exception as e:
            conn.close()
            return False
    
    def get_all_assignments(self) -> List[Dict]:
        """Get all assignments with POC and checklist details"""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute("""
            SELECT pc.*, p.name as poc_name, p.email as poc_email, p.department,
                   c.title as checklist_title, c.checklist_type, c.frequency
            FROM poc_checklists pc
            INNER JOIN pocs p ON pc.poc_id = p.id
            INNER JOIN checklists c ON pc.checklist_id = c.id
            WHERE p.active = 1 AND c.active = 1
            ORDER BY p.name, c.title
        """)
        rows = cursor.fetchall()
        conn.close()
        
        return [{
            'id': row[0],
            'poc_id': row[1],
            'checklist_id': row[2],
            'created_at': row[3],
            'poc_name': row[4],
            'poc_email': row[5],
            'department': row[6],
            'checklist_title': row[7],
            'checklist_type': row[8],
            'frequency': row[9]
        } for row in rows]
    
    def get_dashboard_summary(self) -> Dict:
        """Get simple dashboard summary"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        # Get counts
        cursor.execute("SELECT COUNT(*) FROM pocs WHERE active = 1")
        total_pocs = cursor.fetchone()[0]
        
        cursor.execute("SELECT COUNT(*) FROM checklists WHERE active = 1")
        total_checklists = cursor.fetchone()[0]
        
        cursor.execute("SELECT COUNT(*) FROM poc_checklists")
        total_assignments = cursor.fetchone()[0]
        
        cursor.execute("SELECT COUNT(*) FROM alert_history WHERE email_sent = 1")
        total_alerts_sent = cursor.fetchone()[0]
        
        cursor.execute("SELECT COUNT(*) FROM alert_history WHERE email_sent = 0")
        total_alerts_failed = cursor.fetchone()[0]
        
        conn.close()
        
        return {
            'total_pocs': total_pocs,
            'total_checklists': total_checklists,
            'total_assignments': total_assignments,
            'total_alerts_sent': total_alerts_sent,
            'total_alerts_failed': total_alerts_failed
        }
    
    def get_checklist_status_summary(self) -> List[Dict]:
        """Get checklist status summary with failure reasons and acknowledgments"""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute("""
            SELECT 
                ah.id,
                p.name as poc_name,
                p.email as poc_email,
                c.title as checklist_title,
                c.checklist_type,
                ah.sent_at,
                ah.email_sent,
                ah.email_status,
                ah.notes,
                ah.acknowledged,
                ah.acknowledged_at
            FROM alert_history ah
            INNER JOIN pocs p ON ah.poc_id = p.id
            INNER JOIN checklists c ON ah.checklist_id = c.id
            ORDER BY ah.sent_at DESC
            LIMIT 50
        """)
        rows = cursor.fetchall()
        conn.close()
        
        from datetime import datetime, timedelta
        
        def convert_utc_to_ist(utc_time_str):
            """Convert UTC time string to IST (UTC+5:30)"""
            if not utc_time_str:
                return None
            try:
                # Parse UTC time
                utc_time = datetime.strptime(utc_time_str, '%Y-%m-%d %H:%M:%S')
                # Add 5 hours 30 minutes to convert to IST
                ist_time = utc_time + timedelta(hours=5, minutes=30)
                return ist_time.strftime('%Y-%m-%d %H:%M:%S')
            except:
                return utc_time_str
        
        return [{
            'id': row[0],
            'poc_name': row[1],
            'poc_email': row[2],
            'checklist_title': row[3],
            'checklist_type': row[4],
            'sent_at': convert_utc_to_ist(row[5]),
            'email_sent': row[6],
            'email_status': row[7],
            'notes': row[8],
            'acknowledged': row[9],
            'acknowledged_at': convert_utc_to_ist(row[10]),
            'status': 'SUCCESS' if row[6] == 1 else 'FAILED',
            'failure_reason': row[8] if row[6] == 0 else None,
            'acknowledgment_status': 'ACKNOWLEDGED' if row[9] == 1 else 'PENDING'
        } for row in rows]
