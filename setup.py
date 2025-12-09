"""
Setup script to initialize the Alerts System with sample data
"""
from database import Database

def setup_sample_data():
    """Create sample POCs and checklists for testing"""
    db = Database()
    
    print("Setting up sample data...")
    
    # Create sample POCs
    poc1_id = db.add_poc(
        name="John Doe",
        email="john.doe@example.com",
        department="IT Operations",
        role="System Administrator"
    )
    print(f"Created POC: John Doe (ID: {poc1_id})")
    
    poc2_id = db.add_poc(
        name="Jane Smith",
        email="jane.smith@example.com",
        department="Security",
        role="Security Analyst"
    )
    print(f"Created POC: Jane Smith (ID: {poc2_id})")
    
    poc3_id = db.add_poc(
        name="Bob Johnson",
        email="bob.johnson@example.com",
        department="Infrastructure",
        role="Network Engineer"
    )
    print(f"Created POC: Bob Johnson (ID: {poc3_id})")
    
    # Create sample checklists
    checklist1_id = db.add_checklist(
        title="Monthly Security Review",
        description="Monthly security checklist for POCs",
        checklist_type="SECURITY",
        frequency="MONTHLY"
    )
    print(f"Created Checklist: Monthly Security Review (ID: {checklist1_id})")
    
    checklist2_id = db.add_checklist(
        title="Monthly Compliance Audit",
        description="Monthly compliance verification checklist",
        checklist_type="COMPLIANCE",
        frequency="MONTHLY"
    )
    print(f"Created Checklist: Monthly Compliance Audit (ID: {checklist2_id})")
    
    # Add checklist items
    db.add_checklist_item(checklist1_id, "Review security logs", "Check for suspicious activities", True)
    db.add_checklist_item(checklist1_id, "Update security patches", "Apply latest security updates", True)
    db.add_checklist_item(checklist1_id, "Verify firewall rules", "Review and validate firewall configurations", True)
    db.add_checklist_item(checklist1_id, "Check backup status", "Ensure backups are running successfully", False)
    print(f"Added items to Security Review checklist")
    
    db.add_checklist_item(checklist2_id, "Review compliance documentation", "Verify compliance documents are current", True)
    db.add_checklist_item(checklist2_id, "Conduct internal audit", "Perform internal compliance audit", True)
    db.add_checklist_item(checklist2_id, "Document findings", "Record audit findings in system", True)
    print(f"Added items to Compliance Audit checklist")
    
    # Assign checklists to POCs
    db.assign_checklist_to_poc(poc1_id, checklist1_id)
    db.assign_checklist_to_poc(poc1_id, checklist2_id)
    db.assign_checklist_to_poc(poc2_id, checklist1_id)
    db.assign_checklist_to_poc(poc3_id, checklist2_id)
    print("Assigned checklists to POCs")
    
    print("\nSample data setup complete!")
    print("\nPOCs created:")
    print(f"  - John Doe (john.doe@example.com) - Security Review, Compliance Audit")
    print(f"  - Jane Smith (jane.smith@example.com) - Security Review")
    print(f"  - Bob Johnson (bob.johnson@example.com) - Compliance Audit")


if __name__ == "__main__":
    setup_sample_data()


