"""
Example script demonstrating how to use the Alerts System programmatically
"""
from database import Database
from email_service import MockEmailService
from scheduler import AlertScheduler

# Initialize components
db = Database()
email_service = MockEmailService()
scheduler = AlertScheduler(db, email_service)

print("=" * 50)
print("Alerts System - Example Usage")
print("=" * 50)

# 1. Create a POC
print("\n1. Creating a POC...")
poc_id = db.add_poc(
    name="Test User",
    email="test.user@example.com",
    department="Testing",
    role="Test Engineer"
)
print(f"Created POC with ID: {poc_id}")

# 2. Create a Checklist
print("\n2. Creating a Checklist...")
checklist_id = db.add_checklist(
    title="Test Monthly Checklist",
    description="A test checklist for demonstration",
    checklist_type="TEST",
    frequency="MONTHLY"
)
print(f"Created Checklist with ID: {checklist_id}")

# 3. Add Items to the Checklist
print("\n3. Adding items to the checklist...")
db.add_checklist_item(
    checklist_id=checklist_id,
    item="Review documentation",
    description="Check if documentation is up to date",
    mandatory=True
)
db.add_checklist_item(
    checklist_id=checklist_id,
    item="Run tests",
    description="Execute automated test suite",
    mandatory=True
)
db.add_checklist_item(
    checklist_id=checklist_id,
    item="Update dependencies",
    description="Check for outdated packages",
    mandatory=False
)
print("Added 3 items to the checklist")

# 4. Assign Checklist to POC
print("\n4. Assigning checklist to POC...")
success = db.assign_checklist_to_poc(poc_id, checklist_id)
if success:
    print(f"Checklist {checklist_id} assigned to POC {poc_id}")
else:
    print("Assignment failed (may already exist)")

# 5. Get the full checklist details
print("\n5. Retrieving checklist details...")
checklist = db.get_checklist(checklist_id)
print(f"Checklist: {checklist['title']}")
print(f"Items:")
for item in checklist['items']:
    mandatory = "MANDATORY" if item['mandatory'] else "Optional"
    print(f"  - {item['item']} ({mandatory})")

# 6. Get POC's checklists
print("\n6. Getting POC's assigned checklists...")
poc_checklists = db.get_poc_checklists(poc_id)
print(f"POC has {len(poc_checklists)} assigned checklist(s)")

# 7. Trigger an alert (send email)
print("\n7. Triggering an alert...")
scheduler.run_now()

# 8. Check alert history
print("\n8. Checking alert history for this POC...")
history = db.get_poc_alert_history(poc_id)
print(f"Found {len(history)} alert(s) in history")
for alert in history:
    print(f"  - {alert['checklist_title']} - Status: {alert['email_status']} - {alert['sent_at']}")

# 9. Get all POCs
print("\n9. Getting all POCs...")
all_pocs = db.get_all_pocs()
print(f"Total POCs in system: {len(all_pocs)}")
for poc in all_pocs:
    print(f"  - {poc['name']} ({poc['email']})")

# 10. Get all checklists
print("\n10. Getting all checklists...")
all_checklists = db.get_all_checklists()
print(f"Total Checklists in system: {len(all_checklists)}")
for checklist in all_checklists:
    print(f"  - {checklist['title']}")

print("\n" + "=" * 50)
print("Example completed successfully!")
print("=" * 50)
print("\nTo see the data in the API, run: python app.py")
print("Then visit: http://localhost:5000/api/pocs")


