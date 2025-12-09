"""
SIMPLE REMINDER SYSTEM
Send reminders to email IDs for Rent, Holiday, EB etc
with Daily, Weekly, Monthly scheduling and acknowledgment tracking
"""
from flask import Flask, render_template, request, redirect, url_for, flash, jsonify
from database import Database
from email_service import MockEmailService, EmailService
from scheduler import AlertScheduler
import os
from dotenv import load_dotenv
from datetime import datetime, timedelta

# Load environment variables
load_dotenv()

app = Flask(__name__)
app.secret_key = 'reminder-system-secret-key'

# Initialize database
db = Database()

# Initialize email service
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

scheduler = AlertScheduler(db, email_service)


@app.route('/')
def index():
    """Main dashboard - Simple Reminder System"""
    # Get summary data
    summary = db.get_dashboard_summary()
    checklist_status = db.get_checklist_status_summary()
    
    # Get recent reminders (limit to 10)
    recent_reminders = checklist_status[:10] if checklist_status else []
    
    # Count acknowledgments
    total_acknowledged = sum(1 for r in checklist_status if r.get('acknowledged') == 1)
    total_pending = sum(1 for r in checklist_status if r.get('acknowledged') != 1 and r.get('email_sent') == 1)
    
    return render_template('index.html', 
                         summary=summary,
                         recent_reminders=recent_reminders,
                         total_acknowledged=total_acknowledged,
                         total_pending=total_pending)


@app.route('/reminders')
def reminders():
    """Schedule reminders - Simple interface"""
    pocs = db.get_all_pocs()
    checklists = db.get_all_checklists()
    scheduled_alerts = db.get_all_scheduled_alerts()
    return render_template('schedule.html', pocs=pocs, checklists=checklists, scheduled_alerts=scheduled_alerts)


@app.route('/reminders', methods=['POST'])
def create_reminder():
    """Create a new reminder"""
    try:
        poc_id = int(request.form['poc_id'])
        checklist_id = int(request.form['checklist_id'])
        scheduled_date = request.form['scheduled_date']
        scheduled_time = request.form['scheduled_time']
        notes = request.form.get('notes', '')
        
        # Combine date and time
        scheduled_for = f"{scheduled_date} {scheduled_time}"
        
        # Schedule the reminder
        alert_id = db.schedule_alert(poc_id, checklist_id, scheduled_for, notes)
        flash(f'Reminder scheduled successfully for {scheduled_for}!', 'success')
    except Exception as e:
        flash(f'Error scheduling reminder: {str(e)}', 'error')
    return redirect(url_for('reminders'))


@app.route('/history')
def history():
    """View all reminders history with acknowledgments"""
    # Get all POCs for the dropdown
    pocs = db.get_all_pocs()
    checklist_status = db.get_checklist_status_summary()
    return render_template('summary.html', summary=None, checklist_status=checklist_status, pocs=pocs)


@app.route('/recipients')
def recipients():
    """Manage email recipients"""
    pocs = db.get_all_pocs()
    return render_template('pocs.html', pocs=pocs)


@app.route('/recipients', methods=['POST'])
def create_recipient():
    """Add a new email recipient"""
    try:
        poc_id = db.add_poc(
            name=request.form['name'],
            email=request.form['email'],
            department=request.form.get('department'),
            role=request.form.get('role')
        )
        flash(f'Recipient added successfully!', 'success')
    except Exception as e:
        flash(f'Error adding recipient: {str(e)}', 'error')
    return redirect(url_for('recipients'))


@app.route('/requirements')
def requirements():
    """Manage reminder types (Rent, Holiday, EB etc)"""
    checklists = db.get_all_checklists()
    return render_template('checklists.html', checklists=checklists)


@app.route('/requirements', methods=['POST'])
def create_requirement():
    """Add a new reminder type"""
    try:
        checklist_id = db.add_checklist(
            title=request.form['title'],
            description=request.form.get('description'),
            checklist_type=request.form.get('checklist_type', 'CUSTOM'),
            frequency=request.form.get('frequency', 'MONTHLY')
        )
        flash(f'Requirement added successfully!', 'success')
    except Exception as e:
        flash(f'Error adding requirement: {str(e)}', 'error')
    return redirect(url_for('requirements'))


@app.route('/alerts')
def alerts():
    """Alerts page - send reminders"""
    return render_template('alerts.html')


@app.route('/alerts/trigger', methods=['POST'])
def trigger_alerts():
    """Trigger alerts manually"""
    try:
        scheduler.run_now()
        flash('Alerts triggered successfully!', 'success')
    except Exception as e:
        flash(f'Error triggering alerts: {str(e)}', 'error')
    return redirect(url_for('alerts'))


@app.route('/acknowledge/<token>')
def acknowledge_checklist(token):
    """Handle acknowledgment of reminder receipt"""
    alert = db.get_alert_by_token(token)
    
    if not alert:
        return render_template('acknowledgment_error.html', 
                              message="Invalid acknowledgment link or link has expired.")
    
    if alert['acknowledged'] == 1:
        return render_template('acknowledgment_success.html', 
                              message="This reminder has already been acknowledged.",
                              poc_name=alert['poc_name'],
                              checklist_title=alert['checklist_title'],
                              acknowledged_at=alert['acknowledged_at'])
    
    # Mark as acknowledged
    success = db.acknowledge_alert(token)
    
    if success:
        return render_template('acknowledgment_success.html',
                              message="Thank you! Your acknowledgment has been recorded.",
                              poc_name=alert['poc_name'],
                              checklist_title=alert['checklist_title'],
                              acknowledged_at="Just now")
    else:
        return render_template('acknowledgment_error.html',
                              message="Failed to record acknowledgment. Please try again.")


@app.route('/reminders/<int:alert_id>/delete', methods=['POST'])
def delete_reminder(alert_id):
    """Delete a scheduled reminder"""
    try:
        success = db.delete_scheduled_alert(alert_id)
        if success:
            flash('Reminder deleted successfully!', 'success')
        else:
            flash('Failed to delete reminder', 'error')
    except Exception as e:
        flash(f'Error deleting reminder: {str(e)}', 'error')
    return redirect(url_for('reminders'))


# Legacy route handlers for compatibility
@app.route('/pocs')
def pocs_legacy():
    """Legacy route - redirect to recipients"""
    return redirect(url_for('recipients'))


@app.route('/pocs', methods=['POST'])
def create_poc_legacy():
    """Legacy route - handle POC creation"""
    return create_recipient()


@app.route('/pocs/<int:poc_id>/delete', methods=['POST'])
def delete_poc(poc_id):
    """Delete a recipient"""
    try:
        success = db.delete_poc(poc_id)
        if success:
            flash('Recipient deleted successfully!', 'success')
        else:
            flash('Error deleting recipient', 'error')
    except Exception as e:
        flash(f'Error deleting recipient: {str(e)}', 'error')
    return redirect(url_for('recipients'))


@app.route('/checklists')
def checklists_legacy():
    """Legacy route - redirect to requirements"""
    return redirect(url_for('requirements'))


@app.route('/checklists', methods=['POST'])
def create_checklist_legacy():
    """Legacy route - handle checklist creation"""
    return create_requirement()


@app.route('/checklists/<int:checklist_id>/delete', methods=['POST'])
def delete_checklist(checklist_id):
    """Delete a requirement"""
    try:
        success = db.delete_checklist(checklist_id)
        if success:
            flash('Requirement deleted successfully!', 'success')
        else:
            flash('Error deleting requirement', 'error')
    except Exception as e:
        flash(f'Error deleting requirement: {str(e)}', 'error')
    return redirect(url_for('requirements'))


@app.route('/schedule')
def schedule_legacy():
    """Legacy route - redirect to reminders"""
    return redirect(url_for('reminders'))


@app.route('/schedule', methods=['POST'])
def create_scheduled_alert_legacy():
    """Legacy route - handle reminder creation"""
    return create_reminder()


@app.route('/schedule/<int:alert_id>/delete', methods=['POST'])
def delete_scheduled_alert_legacy(alert_id):
    """Legacy route - delete reminder"""
    return delete_reminder(alert_id)


@app.route('/summary')
def summary_legacy():
    """Legacy route - redirect to history"""
    return redirect(url_for('history'))


if __name__ == '__main__':
    # Create templates directory if it doesn't exist
    os.makedirs('templates', exist_ok=True)
    port = 3000
    print(f"🚀 Starting Simple Reminder System on http://localhost:{port}")
    print(f"📧 Email Mode: {'MOCK (Testing)' if os.getenv('USE_MOCK_EMAIL', 'true').lower() == 'true' else 'REAL Emails'}")
    app.run(debug=True, host='0.0.0.0', port=port)

