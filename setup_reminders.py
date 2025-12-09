"""
Setup script to create Rent, Holiday, EB reminders with sample recipients
"""
from database import Database

def setup_simple_reminders():
    """Create simple reminder system with Rent, Holiday, EB"""
    db = Database()
    
    print("Setting up Simple Reminder System...")
    
    # Check if we already have the basic requirements
    existing_checklists = db.get_all_checklists(active_only=False)
    existing_types = [c['checklist_type'] for c in existing_checklists]
    
    # Create RENT reminder
    if 'RENT' not in existing_types:
        rent_id = db.add_checklist(
            title="Rent Reminder",
            description="Monthly rent payment reminder",
            checklist_type="RENT",
            frequency="MONTHLY"
        )
        print(f"✅ Created RENT reminder (ID: {rent_id})")
    else:
        print("✅ RENT reminder already exists")
    
    # Create HOLIDAY reminder
    if 'HOLIDAY' not in existing_types:
        holiday_id = db.add_checklist(
            title="Holiday Reminder",
            description="Holiday schedule and planning reminder",
            checklist_type="HOLIDAY",
            frequency="WEEKLY"
        )
        print(f"✅ Created HOLIDAY reminder (ID: {holiday_id})")
    else:
        print("✅ HOLIDAY reminder already exists")
    
    # Create EB reminder
    if 'EB' not in existing_types:
        eb_id = db.add_checklist(
            title="EB Bill Reminder",
            description="Electricity bill payment reminder",
            checklist_type="EB",
            frequency="MONTHLY"
        )
        print(f"✅ Created EB reminder (ID: {eb_id})")
    else:
        print("✅ EB reminder already exists")
    
    # Check if we need sample recipients
    existing_pocs = db.get_all_pocs(active_only=False)
    if len(existing_pocs) == 0:
        # Add a few sample recipients
        poc1_id = db.add_poc(
            name="Santhosh",
            email="santhosh@example.com",
            department="Operations",
            role="Manager"
        )
        print(f"✅ Created sample recipient: Santhosh (ID: {poc1_id})")
        
        poc2_id = db.add_poc(
            name="Santi",
            email="santi@example.com",
            department="Finance",
            role="Coordinator"
        )
        print(f"✅ Created sample recipient: Santi (ID: {poc2_id})")
        
        poc3_id = db.add_poc(
            name="Admin",
            email="admin@example.com",
            department="Administration",
            role="Admin"
        )
        print(f"✅ Created sample recipient: Admin (ID: {poc3_id})")
    else:
        print(f"✅ Found {len(existing_pocs)} existing recipients")
    
    print("\n" + "="*60)
    print("🎉 SIMPLE REMINDER SYSTEM READY!")
    print("="*60)
    print("\n📋 Available Reminder Types:")
    checklists = db.get_all_checklists()
    for c in checklists:
        print(f"   • {c['title']} ({c['frequency']})")
    
    print("\n👥 Available Recipients:")
    pocs = db.get_all_pocs()
    for p in pocs:
        print(f"   • {p['name']} ({p['email']})")
    
    print("\n🚀 Next Steps:")
    print("   1. Run: python3 reminder_app.py")
    print("   2. Open: http://localhost:3000")
    print("   3. Schedule reminders for Rent, Holiday, or EB")
    print()


if __name__ == "__main__":
    setup_simple_reminders()


