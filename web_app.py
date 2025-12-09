"""
Web interface for the Alerts System
"""
from flask import Flask, render_template, request, redirect, url_for, flash, jsonify
from database import Database
from email_service import MockEmailService, EmailService
from scheduler import AlertScheduler
import os
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

app = Flask(__name__)
app.secret_key = 'your-secret-key-here'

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
    """Main dashboard"""
    pocs = db.get_all_pocs()
    checklists = db.get_all_checklists()
    return render_template('index.html', pocs=pocs, checklists=checklists)

@app.route('/pocs')
def pocs():
    """POCs management page"""
    pocs = db.get_all_pocs()
    return render_template('pocs.html', pocs=pocs)

@app.route('/pocs', methods=['POST'])
def create_poc():
    """Create a new POC"""
    try:
        poc_id = db.add_poc(
            name=request.form['name'],
            email=request.form['email'],
            department=request.form.get('department'),
            role=request.form.get('role')
        )
        flash(f'POC created successfully!', 'success')
    except Exception as e:
        flash(f'Error creating POC: {str(e)}', 'error')
    return redirect(url_for('pocs'))

@app.route('/checklists')
def checklists():
    """Checklists management page"""
    checklists = db.get_all_checklists()
    return render_template('checklists.html', checklists=checklists)

@app.route('/checklists', methods=['POST'])
def create_checklist():
    """Create a new checklist"""
    try:
        checklist_id = db.add_checklist(
            title=request.form['title'],
            description=request.form.get('description'),
            checklist_type=request.form.get('checklist_type', 'MONTHLY'),
            frequency=request.form.get('frequency', 'MONTHLY')
        )
        flash(f'Checklist created successfully!', 'success')
    except Exception as e:
        flash(f'Error creating checklist: {str(e)}', 'error')
    return redirect(url_for('checklists'))

@app.route('/checklists/<int:checklist_id>')
def checklist_detail(checklist_id):
    """Checklist detail page"""
    checklist = db.get_checklist(checklist_id)
    if not checklist:
        flash('Checklist not found', 'error')
        return redirect(url_for('checklists'))
    return render_template('checklist_detail.html', checklist=checklist)

@app.route('/checklists/<int:checklist_id>/items', methods=['POST'])
def add_checklist_item(checklist_id):
    """Add item to checklist"""
    try:
        item_id = db.add_checklist_item(
            checklist_id=checklist_id,
            item=request.form['item'],
            description=request.form.get('description'),
            mandatory=request.form.get('mandatory') == 'on'
        )
        flash('Item added successfully!', 'success')
    except Exception as e:
        flash(f'Error adding item: {str(e)}', 'error')
    return redirect(url_for('checklist_detail', checklist_id=checklist_id))

@app.route('/assign')
def assign():
    """Assignment page"""
    pocs = db.get_all_pocs()
    checklists = db.get_all_checklists()
    assignments = db.get_all_assignments()
    return render_template('assign.html', pocs=pocs, checklists=checklists, assignments=assignments)

@app.route('/assign', methods=['POST'])
def create_assignment():
    """Create assignment"""
    try:
        success = db.assign_checklist_to_poc(
            poc_id=int(request.form['poc_id']),
            checklist_id=int(request.form['checklist_id'])
        )
        if success:
            flash('Assignment created successfully!', 'success')
        else:
            flash('Assignment already exists', 'warning')
    except Exception as e:
        flash(f'Error creating assignment: {str(e)}', 'error')
    return redirect(url_for('assign'))

@app.route('/alerts')
def alerts():
    """Alerts page"""
    return render_template('alerts.html')

@app.route('/alerts/trigger', methods=['POST'])
def trigger_alerts():
    """Trigger alerts"""
    try:
        scheduler.run_now()
        flash('Alerts triggered successfully!', 'success')
    except Exception as e:
        flash(f'Error triggering alerts: {str(e)}', 'error')
    return redirect(url_for('alerts'))

@app.route('/history')
def history():
    """Alert history page"""
    # Get all POCs for the dropdown
    pocs = db.get_all_pocs()
    return render_template('history.html', pocs=pocs)

@app.route('/pocs/<int:poc_id>/delete', methods=['POST'])
def delete_poc(poc_id):
    """Delete a POC"""
    try:
        success = db.delete_poc(poc_id)
        if success:
            flash(f'POC deleted successfully!', 'success')
        else:
            flash(f'Error deleting POC', 'error')
    except Exception as e:
        flash(f'Error deleting POC: {str(e)}', 'error')
    return redirect(url_for('pocs'))

@app.route('/checklists/<int:checklist_id>/delete', methods=['POST'])
def delete_checklist(checklist_id):
    """Delete a checklist"""
    try:
        success = db.delete_checklist(checklist_id)
        if success:
            flash(f'Checklist deleted successfully!', 'success')
        else:
            flash(f'Error deleting checklist', 'error')
    except Exception as e:
        flash(f'Error deleting checklist: {str(e)}', 'error')
    return redirect(url_for('checklists'))

@app.route('/assignments/<int:poc_id>/<int:checklist_id>/delete', methods=['POST'])
def delete_assignment(poc_id, checklist_id):
    """Delete an assignment"""
    try:
        success = db.delete_assignment(poc_id, checklist_id)
        if success:
            flash(f'Assignment deleted successfully!', 'success')
        else:
            flash(f'Error deleting assignment', 'error')
    except Exception as e:
        flash(f'Error deleting assignment: {str(e)}', 'error')
    return redirect(url_for('assign'))

@app.route('/schedule')
def schedule():
    """Schedule alerts page"""
    pocs = db.get_all_pocs()
    checklists = db.get_all_checklists()
    scheduled_alerts = db.get_all_scheduled_alerts()
    return render_template('schedule.html', pocs=pocs, checklists=checklists, scheduled_alerts=scheduled_alerts)

@app.route('/schedule', methods=['POST'])
def create_scheduled_alert():
    """Create a scheduled alert"""
    try:
        poc_id = int(request.form['poc_id'])
        checklist_id = int(request.form['checklist_id'])
        scheduled_date = request.form['scheduled_date']
        scheduled_time = request.form['scheduled_time']
        notes = request.form.get('notes', '')
        
        # Combine date and time
        scheduled_for = f"{scheduled_date} {scheduled_time}"
        
        # Schedule the alert
        alert_id = db.schedule_alert(poc_id, checklist_id, scheduled_for, notes)
        flash(f'Alert scheduled successfully for {scheduled_for}!', 'success')
    except Exception as e:
        flash(f'Error scheduling alert: {str(e)}', 'error')
    return redirect(url_for('schedule'))

@app.route('/schedule/<int:alert_id>/delete', methods=['POST'])
def delete_scheduled_alert(alert_id):
    """Delete a scheduled alert"""
    try:
        success = db.delete_scheduled_alert(alert_id)
        if success:
            flash('Scheduled alert deleted successfully!', 'success')
        else:
            flash('Failed to delete scheduled alert', 'error')
    except Exception as e:
        flash(f'Error deleting scheduled alert: {str(e)}', 'error')
    return redirect(url_for('schedule'))

@app.route('/schedule/<int:alert_id>/edit', methods=['GET', 'POST'])
def edit_scheduled_alert(alert_id):
    """Edit a scheduled alert"""
    if request.method == 'POST':
        try:
            scheduled_date = request.form['scheduled_date']
            scheduled_time = request.form['scheduled_time']
            notes = request.form.get('notes', '')
            
            # Combine date and time
            scheduled_for = f"{scheduled_date} {scheduled_time}"
            
            # Update the alert
            success = db.update_scheduled_alert(alert_id, scheduled_for, notes)
            if success:
                flash('Scheduled alert updated successfully!', 'success')
            else:
                flash('Failed to update scheduled alert', 'error')
        except Exception as e:
            flash(f'Error updating scheduled alert: {str(e)}', 'error')
        return redirect(url_for('schedule'))
    
    # GET request - show edit form
    scheduled_alerts = db.get_all_scheduled_alerts()
    alert_to_edit = None
    for alert in scheduled_alerts:
        if alert['id'] == alert_id:
            alert_to_edit = alert
            break
    
    if not alert_to_edit:
        flash('Scheduled alert not found', 'error')
        return redirect(url_for('schedule'))
    
    # Parse the scheduled time for the form
    scheduled_for = alert_to_edit['scheduled_for']
    if scheduled_for:
        scheduled_date = scheduled_for.split(' ')[0]
        scheduled_time = scheduled_for.split(' ')[1] if ' ' in scheduled_for else '09:00'
    else:
        scheduled_date = ''
        scheduled_time = '09:00'
    
    pocs = db.get_all_pocs()
    checklists = db.get_all_checklists()
    
    return render_template('edit_schedule.html', 
                         alert=alert_to_edit, 
                         scheduled_date=scheduled_date,
                         scheduled_time=scheduled_time,
                         pocs=pocs, 
                         checklists=checklists)

@app.route('/summary')
def summary():
    """Summary dashboard page"""
    summary_data = db.get_dashboard_summary()
    checklist_status = db.get_checklist_status_summary()
    return render_template('summary.html', summary=summary_data, checklist_status=checklist_status)

@app.route('/acknowledge/<token>')
def acknowledge_checklist(token):
    """Handle acknowledgment of checklist receipt"""
    alert = db.get_alert_by_token(token)
    
    if not alert:
        return render_template('acknowledgment_error.html', 
                              message="Invalid acknowledgment link or link has expired.")
    
    if alert['acknowledged'] == 1:
        return render_template('acknowledgment_success.html', 
                              message="This checklist has already been acknowledged.",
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

if __name__ == '__main__':
    # Create templates directory if it doesn't exist
    os.makedirs('templates', exist_ok=True)
    port = 3000  # Fixed port to avoid conflicts
    print(f"🚀 Starting Alerts System on http://localhost:{port}")
    app.run(debug=True, host='0.0.0.0', port=port)
