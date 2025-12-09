"""
Reminder Scheduler
Schedule reminders, upload in bulk, and manage acknowledgments.
"""
from flask import Flask, render_template_string, request, redirect, url_for, flash, Response
from database import Database
from email_service import MockEmailService, EmailService
from scheduler import AlertScheduler
import os
from dotenv import load_dotenv
import threading
import time
import csv
import io

load_dotenv()

DEFAULT_MESSAGE = "Greetings from TVS Automobiles."

app = Flask(__name__)
app.secret_key = 'super-simple-key'

db = Database()

# Email service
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

# Background scheduler thread
def background_scheduler():
    """Background thread that checks for scheduled alerts every minute"""
    print("🔔 Background scheduler started - checking every minute")
    while True:
        try:
            scheduler.process_scheduled_alerts()
            time.sleep(60)  # Check every minute
        except Exception as e:
            print(f"⚠️ Scheduler error: {e}")
            time.sleep(60)

# Start background scheduler
scheduler_thread = threading.Thread(target=background_scheduler, daemon=True)
scheduler_thread.start()

# HTML Template
HTML_TEMPLATE = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Reminder System</title>
    <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/css/bootstrap.min.css" rel="stylesheet">
    <link href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.5.1/css/all.min.css" rel="stylesheet" integrity="sha512-T2CQgFd6YvOIwR81Va7P8sVkaW1d1yKtL7KtJtAEvtTD5Ot7p2vg6S04Rm5+tJXmL8fzpGDZCBo2x4m3EDC2bQ==" crossorigin="anonymous" referrerpolicy="no-referrer" />
    <style>
        :root {
            --bg-gradient: linear-gradient(135deg, #1f2937 0%, #312e81 45%, #7c3aed 100%);
            --card-bg: rgba(255, 255, 255, 0.92);
            --card-border: rgba(148, 163, 184, 0.25);
            --accent: #7c3aed;
            --accent-soft: #ede9fe;
            --accent-strong: #5b21b6;
            --info: #0ea5e9;
            --info-soft: #e0f2fe;
            --success: #10b981;
            --success-soft: #dcfce7;
            --warning: #f59e0b;
            --warning-soft: #fef3c7;
            --danger: #ef4444;
            --danger-soft: #fee2e2;
        }
        body {
            background: var(--bg-gradient);
            min-height: 100vh;
            padding: 28px 0;
            font-family: 'Inter', 'Segoe UI', sans-serif;
            color: #1f2937;
        }
        .container {
            max-width: 1200px;
            backdrop-filter: blur(6px);
        }
        .page-title {
            font-weight: 700;
            color: #f8fafc;
        }
        .subtitle {
            color: #cbd5f5;
        }
        .dashboard-grid {
            display: grid;
            gap: 20px;
        }
        @media (min-width: 992px) {
            .dashboard-grid {
                grid-template-columns: repeat(2, minmax(0, 1fr));
                align-items: start;
            }
        }
        .card {
            border: none;
            border-radius: 18px;
            background: var(--card-bg);
            box-shadow: 0 18px 45px rgba(15, 23, 42, 0.2);
            border: 1px solid var(--card-border);
        }
        .card::after {
            content: "";
            position: absolute;
            inset: 0;
            border-radius: 18px;
            padding: 1px;
            background: linear-gradient(135deg, rgba(255,255,255,0.12), rgba(124,58,237,0.2));
            -webkit-mask: 
                linear-gradient(#fff 0 0) content-box, 
                linear-gradient(#fff 0 0);
            -webkit-mask-composite: xor;
                    mask-composite: exclude;
            pointer-events: none;
        }
        .card > * {
            position: relative;
        }
        .card-header {
            background: linear-gradient(135deg, rgba(124,58,237,0.12) 0%, rgba(30,64,175,0.08) 100%);
            border-bottom: none;
            padding: 16px 20px;
            border-radius: 18px 18px 0 0 !important;
        }
        .card-header h3 {
            margin: 0;
            font-size: 1.05rem;
            font-weight: 600;
            color: #1e1b4b;
            display: flex;
            align-items: center;
            gap: 8px;
        }
        .card-body {
            padding: 20px;
        }
        .form-control, .form-select {
            border-radius: 10px;
            border: 1px solid #d1d5db;
            padding: 10px 12px;
            font-size: 0.95rem;
        }
        .form-label {
            font-weight: 600;
            font-size: 0.9rem;
            color: #374151;
        }
        .btn-primary {
            background: linear-gradient(135deg, #7c3aed 0%, #4f46e5 100%);
            border: none;
            box-shadow: 0 12px 20px rgba(124, 58, 237, 0.35);
        }
        .btn-warning {
            background: linear-gradient(135deg, #f97316 0%, #f59e0b 100%);
            border: none;
            color: #ffffff;
            box-shadow: 0 12px 20px rgba(249, 115, 22, 0.35);
        }
        .btn-danger {
            background: linear-gradient(135deg, #ef4444 0%, #dc2626 100%);
            border: none;
            box-shadow: 0 12px 20px rgba(239, 68, 68, 0.25);
        }
        .btn-outline-secondary {
            border-color: rgba(148, 163, 184, 0.6);
            border-radius: 10px;
            color: #374151;
        }
        .btn-outline-secondary:hover {
            background: rgba(148, 163, 184, 0.12);
            border-color: rgba(148, 163, 184, 0.9);
        }
        .info-box {
            background: rgba(240, 249, 255, 0.75);
            border: 1px solid rgba(14, 165, 233, 0.25);
            border-radius: 12px;
            padding: 12px 16px;
            font-size: 0.88rem;
            color: #0f172a;
        }
        .stats-card {
            background: linear-gradient(135deg, rgba(255,255,255,0.95) 0%, rgba(226,232,240,0.9) 100%);
            border: 1px solid rgba(148, 163, 184, 0.35);
            border-radius: 14px;
            padding: 16px;
            text-align: center;
            box-shadow: inset 0 0 0 1px rgba(255,255,255,0.25);
        }
        .stats-value {
            font-size: 1.9rem;
            font-weight: 700;
            color: #111827;
        }
        .stats-label {
            font-size: 0.85rem;
            color: #6b7280;
            text-transform: uppercase;
            letter-spacing: .08em;
        }
        .summary-table {
            max-height: 280px;
            overflow-y: auto;
            border: 1px solid rgba(148, 163, 184, 0.35);
            border-radius: 12px;
            background: rgba(255,255,255,0.95);
        }
        .summary-table table {
            margin: 0;
        }
        .summary-table thead th {
            position: sticky;
            top: 0;
            background: rgba(199, 210, 254, 0.65);
            z-index: 1;
            border-bottom: 1px solid rgba(148, 163, 184, 0.4);
            font-size: 0.8rem;
            color: #4b5563;
        }
        .summary-table tbody td {
            font-size: 0.85rem;
            padding-top: 12px;
            padding-bottom: 12px;
            color: #374151;
        }
        .badge-soft {
            border-radius: 999px;
            padding: 6px 12px;
            font-size: 0.75rem;
        }
        .badge-soft.success {
            background: var(--success-soft);
            color: var(--success);
        }
        .badge-soft.info {
            background: var(--info-soft);
            color: var(--info);
        }
        .badge-soft.warning {
            background: var(--warning-soft);
            color: var(--warning);
        }
        .badge-soft.muted {
            background: #f3f4f6;
            color: #4b5563;
        }
        .badge-soft.danger {
            background: var(--danger-soft);
            color: var(--danger);
        }
        .btn {
            border-radius: 10px;
            padding: 10px 16px;
            font-weight: 600;
        }
        .card-body .row + .row {
            margin-top: 10px;
        }
    </style>
</head>
<body>
    <div class="container">
        <div class="mb-4">
            <h1 class="page-title mb-0">Reminder System</h1>
            <p class="subtitle">Schedule, upload, manage, and review reminders — all in one compact view.</p>
        </div>

        {% with messages = get_flashed_messages(with_categories=true) %}
            {% if messages %}
                {% for category, message in messages %}
                    <div class="alert alert-{{ 'danger' if category == 'error' else 'warning' if category == 'warning' else 'success' }} alert-dismissible fade show">
                        {{ message }}
                        <button type="button" class="btn-close" data-bs-dismiss="alert"></button>
                    </div>
                {% endfor %}
            {% endif %}
        {% endwith %}

        <div class="dashboard-grid">
            <!-- Left Column -->
            <div class="d-flex flex-column gap-4">
                <div class="card">
                    <div class="card-header">
                        <h3><i class="fa-solid fa-paper-plane-top text-primary"></i> Schedule Reminder</h3>
                    </div>
                    <div class="card-body">
                        <form method="POST" action="/schedule">
                            <div class="row">
                                <div class="col-md-6 mb-3">
                                    <label class="form-label">Recipient Email</label>
                                    <input type="email" class="form-control" name="email" required placeholder="recipient@example.com">
                                </div>
                                <div class="col-md-6 mb-3">
                                    <label class="form-label">Reminder Type</label>
                                    <select class="form-select" name="checklist_id" required>
                                        <option value="4">Rent</option>
                                        <option value="5">Holiday</option>
                                        <option value="6">EB</option>
                                    </select>
                                </div>
                            </div>
                            <div class="row">
                                <div class="col-md-6 mb-3">
                                    <label class="form-label">Date</label>
                                    <input type="date" class="form-control" name="date" required>
                                </div>
                                <div class="col-md-6 mb-3">
                                    <label class="form-label">Time</label>
                                    <input type="time" class="form-control" name="time" required>
                                </div>
                            </div>
                            <div class="mb-3">
                                <label class="form-label">Notes (optional)</label>
                                <textarea class="form-control" name="notes" rows="2" placeholder="Defaults to &ldquo;Greetings from TVS Automobiles.&rdquo;"></textarea>
                            </div>
                            <button type="submit" class="btn btn-primary w-100">
                                ✅ Schedule Reminder
                            </button>
                        </form>
                    </div>
                </div>

                <div class="card">
                    <div class="card-header">
                        <h3><i class="fa-solid fa-wrench text-danger"></i> Maintenance</h3>
                    </div>
                    <div class="card-body">
                        <form method="POST" action="/clear_reminders" onsubmit="return confirm('Clear selected reminders? This cannot be undone.');">
                            <div class="row align-items-end">
                                <div class="col-md-8 mb-3">
                                    <label class="form-label">Select reminders to clear</label>
                                    <select class="form-select" name="scope" required>
                                        <option value="pending">Pending reminders (unsent only)</option>
                                        <option value="future">Future pending reminders</option>
                                        <option value="all">All scheduled reminders (keeps history)</option>
                                    </select>
                                </div>
                                <div class="col-md-4 mb-3">
                                    <button type="submit" class="btn btn-danger w-100">
                                        🧹 Clear Reminders
                                    </button>
                                </div>
                            </div>
                            <p class="text-muted mb-0">Tip: use after testing or a bulk upload trial run.</p>
                        </form>
                    </div>
                </div>
            </div>

            <!-- Right Column -->
            <div class="d-flex flex-column gap-4">
                <div class="card">
                    <div class="card-header">
                        <h3><i class="fa-solid fa-file-arrow-up text-warning"></i> Bulk Upload</h3>
                    </div>
                    <div class="card-body">
                        <form method="POST" action="/bulk_schedule" enctype="multipart/form-data">
                            <div class="row">
                                <div class="col-md-6 mb-3">
                                    <label class="form-label">CSV File</label>
                                    <input type="file" class="form-control" name="file" accept=".csv" required>
                                    <div class="form-text">Columns: email, checklist, notes (optional), date/time (optional).</div>
                                </div>
                                <div class="col-md-3 mb-3">
                                    <label class="form-label">Default Date</label>
                                    <input type="date" class="form-control" name="bulk_date" required>
                                </div>
                                <div class="col-md-3 mb-3">
                                    <label class="form-label">Default Time</label>
                                    <input type="time" class="form-control" name="bulk_time" required>
                                </div>
                            </div>
                            <div class="mb-3">
                                <label class="form-label">How it works</label>
                                <div class="info-box">
                                    <p class="mb-2"><i class="fa-solid fa-layer-group text-primary me-1"></i> Each row becomes a reminder.</p>
                                    <p class="mb-2"><i class="fa-solid fa-house text-success me-1"></i> Checklist values:
                                        <span class="badge-soft info"><i class="fa-solid fa-house me-1"></i>Rent</span>
                                        <span class="badge-soft warning"><i class="fa-solid fa-umbrella-beach me-1"></i>Holiday</span>
                                        <span class="badge-soft success"><i class="fa-solid fa-bolt me-1"></i>EB</span>
                                    </p>
                                    <p class="mb-0"><i class="fa-solid fa-clock text-warning me-1"></i> Row date/time override defaults when provided.</p>
                                </div>
                            </div>
                            <div class="d-flex gap-2">
                                <button type="submit" class="btn btn-warning flex-grow-1">
                                    📥 Upload &amp; Schedule
                                </button>
                                <a class="btn btn-outline-secondary" href="/sample_csv" download>
                                    ⬇️ Download Template
                                </a>
                            </div>
                        </form>
                    </div>
                </div>

                <div class="card">
                    <div class="card-header">
                        <h3><i class="fa-solid fa-chart-line text-success"></i> Summary</h3>
                    </div>
                    <div class="card-body">
                        <div class="row g-3 mb-3">
                            <div class="col-4">
                                <div class="stats-card">
                                    <div class="stats-value">{{ total_scheduled }}</div>
                                    <div class="stats-label">Scheduled</div>
                                </div>
                            </div>
                            <div class="col-4">
                                <div class="stats-card">
                                    <div class="stats-value text-success">{{ total_sent }}</div>
                                    <div class="stats-label">Sent</div>
                                </div>
                            </div>
                            <div class="col-4">
                                <div class="stats-card">
                                    <div class="stats-value text-warning">{{ total_acknowledged }}</div>
                                    <div class="stats-label">Acknowledged</div>
                                </div>
                            </div>
                        </div>

                        {% if recent_scheduled %}
                        <div class="summary-table mb-3">
                            <table class="table">
                                <thead>
                                    <tr>
                                        <th>Email</th>
                                        <th>Type</th>
                                        <th>Scheduled</th>
                                        <th>Status</th>
                                        <th>Ack</th>
                                    </tr>
                                </thead>
                                <tbody>
                                    {% for item in recent_scheduled %}
                                    <tr>
                                        <td>{{ item.email }}</td>
                                        <td>
                                            {% if 'Rent' in item.type %}
                                                <span class="badge-soft info"><i class="fa-solid fa-house me-1"></i>{{ item.type }}</span>
                                            {% elif 'Holiday' in item.type %}
                                                <span class="badge-soft warning"><i class="fa-solid fa-umbrella-beach me-1"></i>{{ item.type }}</span>
                                            {% elif 'EB' in item.type %}
                                                <span class="badge-soft success"><i class="fa-solid fa-bolt me-1"></i>{{ item.type }}</span>
                                            {% else %}
                                                <span class="badge-soft muted"><i class="fa-solid fa-list me-1"></i>{{ item.type }}</span>
                                            {% endif %}
                                        </td>
                                        <td>{{ item.scheduled_for }}</td>
                                        <td>
                                            {% if item.sent == 'SENT' %}
                                                <span class="badge-soft success">Sent</span>
                                            {% elif item.sent == 'SCHEDULED' %}
                                                <span class="badge-soft warning">Waiting</span>
                                            {% else %}
                                                <span class="badge-soft danger">Failed</span>
                                            {% endif %}
                                        </td>
                                        <td>
                                            {% if item.ack == 1 %}
                                                <span class="badge-soft success">Yes</span>
                                            {% else %}
                                                <span class="badge-soft muted">Pending</span>
                                            {% endif %}
                                        </td>
                                    </tr>
                                    {% endfor %}
                                </tbody>
                            </table>
                        </div>
                        {% else %}
                        <div class="info-box text-center">
                            <i class="fa-solid fa-envelope-open-text text-muted mb-1"></i>
                            No reminders yet — add one using the form or bulk upload.
                        </div>
                        {% endif %}

                        <form method="POST" action="/send_now" onsubmit="return confirm('Send all waiting reminders now?');">
                            <button type="submit" class="btn btn-outline-primary w-100">
                                📤 Send All Waiting Reminders
                            </button>
                        </form>
                    </div>
                </div>
            </div>
        </div>
    </div>

    <script src="https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/js/bootstrap.bundle.min.js"></script>
    <script>
        const today = new Date().toISOString().split('T')[0];
        document.querySelectorAll('input[type="date"]').forEach(input => {
            input.min = today;
            if (!input.value) {
                input.value = today;
            }
        });

        const defaultTime = new Date();
        defaultTime.setHours(defaultTime.getHours() + 1);
        const timeString = defaultTime.toTimeString().slice(0, 5);
        document.querySelectorAll('input[type="time"]').forEach(input => {
            if (!input.value) {
                input.value = timeString;
            }
        });
    </script>
</body>
</html>
"""


@app.route('/')
def index():
    """Main page - schedule and summary"""
    # Get all scheduled alerts
    all_alerts = db.get_all_scheduled_alerts()
    
    # Calculate summary
    total_scheduled = len(all_alerts)
    total_sent = sum(1 for a in all_alerts if a.get('email_sent') == 1)
    total_acknowledged = sum(1 for a in all_alerts if a.get('acknowledged') == 1)
    
    # Get recent scheduled (limit to 20)
    recent_scheduled = all_alerts[:20]
    
    # Simplify for template
    simplified = []
    for alert in recent_scheduled:
        simplified.append({
            'email': alert.get('poc_email', 'N/A'),
            'type': alert.get('checklist_title', 'N/A'),
            'scheduled_for': alert.get('scheduled_for', '')[:16] if alert.get('scheduled_for') else 'N/A',
            'sent': alert.get('email_status', 'SCHEDULED'),
            'ack': alert.get('acknowledged', 0)
        })
    
    return render_template_string(HTML_TEMPLATE,
                                 total_scheduled=total_scheduled,
                                 total_sent=total_sent,
                                 total_acknowledged=total_acknowledged,
                                 recent_scheduled=simplified)


@app.route('/schedule', methods=['POST'])
def schedule():
    """Handle schedule form submission"""
    try:
        email = request.form['email']
        checklist_id = int(request.form['checklist_id'])
        date = request.form['date']
        time = request.form['time']
        notes = request.form.get('notes', '').strip() or DEFAULT_MESSAGE
        
        # Combine date and time
        scheduled_for = f"{date} {time}"
        
        # Find or create POC
        from database import Database
        all_pocs = db.get_all_pocs(active_only=False)
        poc = None
        for p in all_pocs:
            if p['email'].lower() == email.lower():
                poc = p
                break
        
        if not poc:
            poc_id = db.add_poc(name=email.split('@')[0], email=email)
            poc = db.get_poc(poc_id)
        else:
            poc_id = poc['id']

        # Duplicate prevention
        if db.has_pending_alert(poc_id, checklist_id):
            flash('⚠️ A pending reminder already exists for this email and checklist. No new reminder created.', 'warning')
            return redirect(url_for('index'))
        
        # Schedule the alert
        alert_id = db.schedule_alert(poc_id, checklist_id, scheduled_for, notes)
        flash(f'✅ Reminder scheduled successfully for {scheduled_for}!', 'success')
        
    except Exception as e:
        flash(f'❌ Error scheduling reminder: {str(e)}', 'error')
    
    return redirect(url_for('index'))


@app.route('/bulk_schedule', methods=['POST'])
def bulk_schedule():
    """Handle bulk schedule CSV upload"""
    try:
        if 'file' not in request.files or request.files['file'].filename == '':
            flash('❌ No CSV file selected', 'error')
            return redirect(url_for('index'))

        file = request.files['file']
        bulk_date = request.form.get('bulk_date')
        bulk_time = request.form.get('bulk_time')

        if not bulk_date or not bulk_time:
            flash('❌ Default date and time are required', 'error')
            return redirect(url_for('index'))

        # Prepare CSV reader
        stream = io.StringIO(file.stream.read().decode('utf-8', errors='ignore'))
        reader = csv.DictReader(stream)

        # Validate headers
        headers = [h.strip().lower() for h in reader.fieldnames or []]
        required_headers = {'email', 'checklist'}
        if not required_headers.issubset(set(headers)):
            flash('❌ CSV must contain headers: email, checklist (notes, date, time optional)', 'error')
            return redirect(url_for('index'))

        # Helper to map checklist title/type to ID
        checklist_map = {}
        for checklist in db.get_all_checklists():
            checklist_map[checklist['title'].strip().lower()] = checklist['id']
            checklist_map[checklist['checklist_type'].strip().lower()] = checklist['id']

        total_rows = 0
        scheduled = 0
        errors = []

        for row in reader:
            total_rows += 1
            try:
                email = (row.get('email') or '').strip()
                checklist_name = (row.get('checklist') or '').strip().lower()
                notes = (row.get('notes') or '').strip() or DEFAULT_MESSAGE
                row_date = (row.get('date') or '').strip()
                row_time = (row.get('time') or '').strip()

                if not email:
                    raise ValueError('Missing email')
                if not checklist_name:
                    raise ValueError('Missing checklist')

                # Find checklist ID
                if checklist_name not in checklist_map:
                    raise ValueError(f'Unknown checklist: {row.get("checklist")}')
                checklist_id = checklist_map[checklist_name]

                # Use row-specific date/time if provided, else default
                scheduled_date = row_date if row_date else bulk_date
                scheduled_time = row_time if row_time else bulk_time
                scheduled_for = f"{scheduled_date} {scheduled_time}"

                # Find or create POC
                poc = next((p for p in db.get_all_pocs(active_only=False) if p['email'].lower() == email.lower()), None)
                if not poc:
                    poc_id = db.add_poc(name=email.split('@')[0], email=email)
                else:
                    poc_id = poc['id']

                if db.has_pending_alert(poc_id, checklist_id):
                    errors.append(f"{email} already has a pending reminder for {row.get('checklist')}")
                    continue

                # Schedule alert
                db.schedule_alert(poc_id, checklist_id, scheduled_for, notes)
                scheduled += 1

            except Exception as e:
                errors.append(f"Row {total_rows}: {str(e)}")

        if errors:
            flash(f'⚠️ Scheduled {scheduled}/{total_rows} reminders. Issues: ' + '; '.join(errors[:5]), 'warning')
        else:
            flash(f'✅ Bulk scheduling successful! Scheduled {scheduled} reminders.', 'success')

    except Exception as e:
        flash(f'❌ Bulk scheduling failed: {str(e)}', 'error')

    return redirect(url_for('index'))


@app.route('/sample_csv')
def sample_csv():
    """Download a pre-filled CSV template for bulk upload"""
    sample_content = (
        "email,checklist,notes,date,time\n"
        "john.doe@example.com,Rent,Rent reminder,2025-11-15,09:00\n"
        "jane.smith@example.com,Holiday,Holiday checklist,2025-11-16,10:30\n"
        "ops.team@example.com,EB,Monthly EB payment reminder,2025-11-17,14:00\n"
    )
    return Response(
        sample_content,
        mimetype='text/csv',
        headers={
            'Content-Disposition': 'attachment; filename=reminder_template.csv'
        }
    )


@app.route('/send_now', methods=['POST'])
def send_now():
    """Send all waiting reminders now"""
    try:
        scheduler.run_now()
        flash('✅ All waiting reminders sent successfully!', 'success')
    except Exception as e:
        flash(f'❌ Error sending reminders: {str(e)}', 'error')
    return redirect(url_for('index'))


@app.route('/clear_reminders', methods=['POST'])
def clear_reminders():
    """Clear scheduled reminders based on selected scope"""
    scope = request.form.get('scope', 'pending')
    try:
        deleted = db.clear_alerts(scope)
        if deleted == 0:
            flash('ℹ️ No reminders matched the selected scope.', 'info')
        else:
            flash(f'🧹 Cleared {deleted} reminders ({scope}).', 'success')
    except Exception as e:
        flash(f'❌ Failed to clear reminders: {str(e)}', 'error')
    return redirect(url_for('index'))


@app.route('/acknowledge/<token>')
def acknowledge_checklist(token):
    """Handle acknowledgment of reminder receipt"""
    alert = db.get_alert_by_token(token)
    
    if not alert:
        return render_template_string("""
        <!DOCTYPE html>
        <html><head><title>Error</title>
        <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/css/bootstrap.min.css" rel="stylesheet">
        </head><body class="bg-light d-flex justify-content-center align-items-center" style="min-height:100vh">
        <div class="card p-5 text-center">
            <h1 class="text-danger mb-3">❌ Error</h1>
            <p>Invalid acknowledgment link or link has expired.</p>
            <a href="/" class="btn btn-primary">Go Back Home</a>
        </div></body></html>
        """)
    
    if alert['acknowledged'] == 1:
        return render_template_string("""
        <!DOCTYPE html>
        <html><head><title>Already Acknowledged</title>
        <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/css/bootstrap.min.css" rel="stylesheet">
        </head><body class="bg-light d-flex justify-content-center align-items-center" style="min-height:100vh">
        <div class="card p-5 text-center">
            <h1 class="text-success mb-3">✅ Already Acknowledged</h1>
            <p>This reminder has already been acknowledged.</p>
            <p class="text-muted">Reminder: {{alert.checklist_title}}</p>
            <a href="/" class="btn btn-primary">Go Back Home</a>
        </div></body></html>
        """, alert=alert)
    
    # Mark as acknowledged
    success = db.acknowledge_alert(token)
    
    if success:
        return render_template_string("""
        <!DOCTYPE html>
        <html><head><title>Thank You!</title>
        <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/css/bootstrap.min.css" rel="stylesheet">
        </head><body class="bg-light d-flex justify-content-center align-items-center" style="min-height:100vh">
        <div class="card p-5 text-center">
            <h1 class="text-success mb-3">✅ Thank You!</h1>
            <p>Your acknowledgment has been recorded.</p>
            <p class="text-muted">Reminder: {{alert.checklist_title}}</p>
            <a href="/" class="btn btn-primary">Go Back Home</a>
        </div></body></html>
        """, alert=alert)
    else:
        return render_template_string("""
        <!DOCTYPE html>
        <html><head><title>Error</title>
        <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/css/bootstrap.min.css" rel="stylesheet">
        </head><body class="bg-light d-flex justify-content-center align-items-center" style="min-height:100vh">
        <div class="card p-5 text-center">
            <h1 class="text-danger mb-3">❌ Error</h1>
            <p>Failed to record acknowledgment. Please try again.</p>
            <a href="/" class="btn btn-primary">Go Back Home</a>
        </div></body></html>
        """)


if __name__ == '__main__':
    port = 3000
    print(f"\n╔═══════════════════════════════════════════════════════════╗")
    print(f"║                                                           ║")
    print(f"║     🎉 SIMPLE REMINDER SYSTEM STARTED!                    ║")
    print(f"║                                                           ║")
    print(f"║     Open: http://localhost:{port}                          ║")
    print(f"║                                                           ║")
    print(f"╚═══════════════════════════════════════════════════════════╝\n")
    app.run(debug=True, host='0.0.0.0', port=port)

