#!/usr/bin/env python3
"""
Script to clean up duplicate scheduled alerts and verify the system is working correctly
"""
from database import Database

def cleanup_duplicates():
    """Clean up duplicate scheduled alerts"""
    db = Database()
    
    print("🔍 Checking for duplicate scheduled alerts...")
    
    # Find duplicates
    conn = db.get_connection()
    cursor = conn.cursor()
    cursor.execute('''
        SELECT poc_id, checklist_id, scheduled_for, COUNT(*) as count, GROUP_CONCAT(id) as ids
        FROM alert_history 
        WHERE is_scheduled = 1
        GROUP BY poc_id, checklist_id, scheduled_for
        HAVING COUNT(*) > 1
        ORDER BY count DESC
    ''')
    duplicates = cursor.fetchall()
    conn.close()
    
    if not duplicates:
        print("✅ No duplicate alerts found!")
        return
    
    print(f"❌ Found {len(duplicates)} groups of duplicate alerts:")
    
    total_deleted = 0
    for dup in duplicates:
        poc_id, checklist_id, scheduled_for, count, ids = dup
        ids_list = [int(x) for x in ids.split(',')]
        
        print(f"\n📋 POC {poc_id}, Checklist {checklist_id}, Schedule {scheduled_for}")
        print(f"   Count: {count}, IDs: {ids_list}")
        
        # Keep the one that was sent, or the oldest one if none were sent
        conn = db.get_connection()
        cursor = conn.cursor()
        cursor.execute('''
            SELECT id, email_sent, sent_at 
            FROM alert_history 
            WHERE id IN ({})
            ORDER BY email_sent DESC, id ASC
        '''.format(','.join(map(str, ids_list))))
        rows = cursor.fetchall()
        conn.close()
        
        keep_id = rows[0][0]  # First row (sent or oldest)
        delete_ids = [row[0] for row in rows[1:]]
        
        print(f"   ✅ Keeping ID {keep_id}")
        print(f"   🗑️  Deleting IDs: {delete_ids}")
        
        for delete_id in delete_ids:
            success = db.delete_scheduled_alert(delete_id)
            if success:
                total_deleted += 1
                print(f"      ✅ Deleted ID {delete_id}")
            else:
                print(f"      ❌ Failed to delete ID {delete_id}")
    
    print(f"\n🎉 Cleanup complete! Deleted {total_deleted} duplicate alerts.")

def verify_system():
    """Verify the system is working correctly"""
    db = Database()
    
    print("\n🔍 Verifying system state...")
    
    # Check all scheduled alerts
    all_scheduled = db.get_all_scheduled_alerts()
    print(f"📊 Total scheduled alerts: {len(all_scheduled)}")
    
    sent_count = sum(1 for alert in all_scheduled if alert['email_sent'] == 1)
    unsent_count = len(all_scheduled) - sent_count
    
    print(f"   ✅ Sent: {sent_count}")
    print(f"   ⏳ Unsent: {unsent_count}")
    
    # Check alerts ready to be sent
    ready_alerts = db.get_scheduled_alerts()
    print(f"🚀 Alerts ready to be sent: {len(ready_alerts)}")
    
    if ready_alerts:
        print("   📋 Ready alerts:")
        for alert in ready_alerts:
            print(f"      ID {alert['id']}: {alert['checklist_title']} for {alert['poc_name']}")
            print(f"         Scheduled for: {alert['scheduled_for']}")
    else:
        print("   ✅ No alerts ready to be sent")
    
    # Test duplicate prevention
    print("\n🧪 Testing duplicate prevention...")
    test_result = db.schedule_alert(5, 1, "2025-10-26 16:05", "Test duplicate prevention")
    test_result2 = db.schedule_alert(5, 1, "2025-10-26 16:05", "Test duplicate prevention")
    
    if test_result == test_result2:
        print("   ✅ Duplicate prevention working correctly")
        # Clean up test alert
        db.delete_scheduled_alert(test_result)
        print("   🧹 Test alert cleaned up")
    else:
        print("   ❌ Duplicate prevention failed!")

if __name__ == "__main__":
    print("🚀 Starting Alerts System Cleanup and Verification")
    print("=" * 60)
    
    cleanup_duplicates()
    verify_system()
    
    print("\n" + "=" * 60)
    print("✅ Cleanup and verification complete!")
    print("\n📝 Recommendations:")
    print("   1. Don't run multiple scheduler processes simultaneously")
    print("   2. Use the web interface to schedule alerts")
    print("   3. Monitor the system for any new duplicates")
    print("   4. Run this cleanup script periodically if needed")


