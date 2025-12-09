"""
API endpoints for the Alerts System
"""
from flask import Flask, request, jsonify
from flask_cors import CORS
from database import Database
from email_service import MockEmailService, EmailService
from scheduler import AlertScheduler
import os
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = Flask(__name__)
CORS(app)

# Initialize database
db = Database()

# Initialize email service based on environment
if os.getenv('USE_MOCK_EMAIL', 'true').lower() == 'true':
    email_service = MockEmailService()
else:
    email_service = EmailService(
        smtp_server=os.getenv('SMTP_SERVER', 'smtp.gmail.com'),
        smtp_port=int(os.getenv('SMTP_PORT', '587')),
        sender_email=os.getenv('SENDER_EMAIL', ''),
        sender_password=os.getenv('SENDER_PASSWORD', ''),
        use_tls=True
    )

# Initialize scheduler
scheduler = AlertScheduler(db, email_service)


# POC Endpoints
@app.route('/api/pocs', methods=['GET'])
def get_pocs():
    """Get all POCs"""
    active_only = request.args.get('active_only', 'true').lower() == 'true'
    pocs = db.get_all_pocs(active_only=active_only)
    return jsonify(pocs)


@app.route('/api/pocs', methods=['POST'])
def create_poc():
    """Create a new POC"""
    data = request.json
    try:
        poc_id = db.add_poc(
            name=data['name'],
            email=data['email'],
            department=data.get('department'),
            role=data.get('role')
        )
        return jsonify({'id': poc_id, 'message': 'POC created successfully'}), 201
    except Exception as e:
        return jsonify({'error': str(e)}), 400


@app.route('/api/pocs/<int:poc_id>', methods=['GET'])
def get_poc(poc_id):
    """Get a specific POC"""
    poc = db.get_poc(poc_id)
    if poc:
        return jsonify(poc)
    return jsonify({'error': 'POC not found'}), 404


# Checklist Endpoints
@app.route('/api/checklists', methods=['GET'])
def get_checklists():
    """Get all checklists"""
    active_only = request.args.get('active_only', 'true').lower() == 'true'
    checklists = db.get_all_checklists(active_only=active_only)
    return jsonify(checklists)


@app.route('/api/checklists', methods=['POST'])
def create_checklist():
    """Create a new checklist"""
    data = request.json
    try:
        checklist_id = db.add_checklist(
            title=data['title'],
            description=data.get('description'),
            checklist_type=data.get('checklist_type', 'MONTHLY'),
            frequency=data.get('frequency', 'MONTHLY')
        )
        return jsonify({'id': checklist_id, 'message': 'Checklist created successfully'}), 201
    except Exception as e:
        return jsonify({'error': str(e)}), 400


@app.route('/api/checklists/<int:checklist_id>', methods=['GET'])
def get_checklist(checklist_id):
    """Get a specific checklist with items"""
    checklist = db.get_checklist(checklist_id)
    if checklist:
        return jsonify(checklist)
    return jsonify({'error': 'Checklist not found'}), 404


@app.route('/api/checklists/<int:checklist_id>/items', methods=['POST'])
def add_checklist_item(checklist_id):
    """Add an item to a checklist"""
    data = request.json
    try:
        item_id = db.add_checklist_item(
            checklist_id=checklist_id,
            item=data['item'],
            description=data.get('description'),
            mandatory=data.get('mandatory', True)
        )
        return jsonify({'id': item_id, 'message': 'Item added successfully'}), 201
    except Exception as e:
        return jsonify({'error': str(e)}), 400


# Assignment Endpoints
@app.route('/api/assign', methods=['POST'])
def assign_checklist():
    """Assign a checklist to a POC"""
    data = request.json
    try:
        success = db.assign_checklist_to_poc(
            poc_id=data['poc_id'],
            checklist_id=data['checklist_id']
        )
        if success:
            return jsonify({'message': 'Checklist assigned successfully'}), 201
        else:
            return jsonify({'error': 'Assignment already exists'}), 400
    except Exception as e:
        return jsonify({'error': str(e)}), 400


@app.route('/api/pocs/<int:poc_id>/checklists', methods=['GET'])
def get_poc_checklists(poc_id):
    """Get all checklists assigned to a POC"""
    checklists = db.get_poc_checklists(poc_id)
    return jsonify(checklists)


# Alert Endpoints
@app.route('/api/alerts/trigger', methods=['POST'])
def trigger_alerts():
    """Manually trigger alerts"""
    try:
        scheduler.run_now()
        return jsonify({'message': 'Alerts triggered successfully'}), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/api/pocs/<int:poc_id>/history', methods=['GET'])
def get_poc_history(poc_id):
    """Get alert history for a POC"""
    history = db.get_poc_alert_history(poc_id)
    return jsonify(history)


# Health Check
@app.route('/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({'status': 'healthy', 'message': 'Alerts System is running'})


if __name__ == '__main__':
    port = int(os.getenv('PORT', 5000))
    app.run(debug=True, host='0.0.0.0', port=port)

