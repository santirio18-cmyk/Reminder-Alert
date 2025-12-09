# Reminder System

A simple, automated reminder scheduling system for sending email reminders (Rent, Holiday, EB) with acknowledgment tracking.

## Features

- ✅ **Simple Scheduling** - Schedule reminders with email, type, date, and time
- ✅ **Bulk Upload** - Upload CSV files to schedule multiple reminders at once
- ✅ **Automatic Sending** - Background scheduler automatically sends reminders at scheduled times
- ✅ **Acknowledgment Tracking** - Recipients can acknowledge receipt via email link
- ✅ **Summary Dashboard** - View all scheduled, sent, and acknowledged reminders
- ✅ **Cleanup Tools** - Remove test or pending reminders easily
- ✅ **Duplicate Prevention** - Prevents scheduling duplicate reminders

## Quick Start

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Configure Email

Create a `.env` file:

```bash
SENDER_EMAIL=your_email@gmail.com
SENDER_PASSWORD=your_app_password
SMTP_SERVER=smtp.gmail.com
SMTP_PORT=587
USE_MOCK_EMAIL=false
```

**For Gmail:**
- Enable 2-Step Verification
- Generate App Password: https://myaccount.google.com/apppasswords
- Use the app password (not your regular password)

### 3. Initialize Database

```bash
python3 setup_reminders.py
```

This creates:
- Rent Reminder (Monthly)
- Holiday Reminder (Weekly)
- EB Bill Reminder (Monthly)

### 4. Start the Application

```bash
python3 simple_scheduler.py
```

Open: **http://localhost:3000**

## Usage

### Schedule Single Reminder

1. Fill in the form:
   - Recipient Email
   - Reminder Type (Rent/Holiday/EB)
   - Date and Time
   - Notes (optional - defaults to "Greetings from TVS Automobiles.")

2. Click "✅ Schedule Reminder"

The reminder will be sent automatically at the scheduled time!

### Bulk Upload

1. Download the CSV template (click "⬇️ Download Template")
2. Fill in the CSV with:
   - `email` - Recipient email address
   - `checklist` - Type (Rent/Holiday/EB)
   - `notes` - Optional notes
   - `date` - Optional (uses default if empty)
   - `time` - Optional (uses default if empty)
3. Upload the CSV file
4. Set default date/time (used if CSV rows don't specify)
5. Click "📥 Upload & Schedule"

### View Summary

The dashboard shows:
- **Scheduled** - Total reminders scheduled
- **Sent** - Total reminders sent
- **Acknowledged** - Total reminders acknowledged

Recent reminders are listed in the table below.

### Maintenance

Use the "Maintenance" section to:
- Clear pending reminders (unsent)
- Clear future pending reminders
- Clear all scheduled reminders

## CSV Format

```csv
email,checklist,notes,date,time
john@example.com,Rent,Rent reminder,2025-11-15,09:00
jane@example.com,Holiday,Holiday checklist,2025-11-16,10:30
ops@example.com,EB,Monthly EB payment,2025-11-17,14:00
```

**Checklist Values:**
- `Rent` - Rent Reminder
- `Holiday` - Holiday Reminder
- `EB` - EB Bill Reminder

## How It Works

1. **Schedule** - You schedule reminders (single or bulk)
2. **Background Scheduler** - Checks every 60 seconds for due reminders
3. **Automatic Sending** - Sends emails automatically when time arrives
4. **Acknowledgment** - Recipients click link in email to acknowledge
5. **Tracking** - See all statuses on the dashboard

## Project Structure

```
.
├── simple_scheduler.py      # Main application (Flask web app)
├── database.py              # Database operations
├── email_service.py         # Email sending (real & mock)
├── scheduler.py             # Background scheduler
├── setup_reminders.py       # Initialize reminder types
├── cleanup_reminders.py     # CLI cleanup tool
├── requirements.txt         # Python dependencies
├── templates/               # HTML templates
└── alerts.db               # SQLite database (created automatically)
```

## Environment Variables

| Variable | Description | Default |
|----------|-------------|---------|
| `SENDER_EMAIL` | Email address to send from | Required |
| `SENDER_PASSWORD` | Email password/app password | Required |
| `SMTP_SERVER` | SMTP server address | `smtp.gmail.com` |
| `SMTP_PORT` | SMTP server port | `587` |
| `USE_MOCK_EMAIL` | Use mock email service (testing) | `true` |

## Features in Detail

### Automatic Sending
- Background thread checks every 60 seconds
- Sends reminders automatically when scheduled time arrives
- No manual intervention needed

### Duplicate Prevention
- Prevents scheduling same email + checklist type while one is pending
- Shows warning if duplicate detected

### Email Template
- Includes "Welcome to TVS Automobile Solutions!"
- Default notes: "Greetings from TVS Automobiles."
- Sign-off: "Thank You, SCM Admin Team, TVS Automobile Solutions"

### Acknowledgment
- Each email includes acknowledgment link
- Clicking link records acknowledgment
- Dashboard shows acknowledgment status

## Deployment

### For Production

1. Set `USE_MOCK_EMAIL=false` in `.env`
2. Use production WSGI server (gunicorn, uwsgi)
3. Set up as system service (systemd)
4. Use PostgreSQL instead of SQLite for production
5. Set up proper domain and HTTPS

### Example: Deploy to Render/Heroku

```bash
# Procfile
web: gunicorn simple_scheduler:app --bind 0.0.0.0:$PORT

# requirements.txt (already exists)
# Add gunicorn if not present
```

## Troubleshooting

**Emails not sending?**
- Check `.env` file has correct credentials
- Verify SMTP settings
- For Gmail, ensure app password is used
- Check logs in console

**Duplicate reminders?**
- Use "Maintenance" → "Clear All" to clean up
- Duplicate prevention now active for new reminders

**App not starting?**
- Check port 3000 is not in use
- Verify all dependencies installed
- Check database file permissions

## Development

### Run in Development Mode

```bash
python3 simple_scheduler.py
```

Auto-reload enabled in debug mode.

### Run Tests

```bash
python3 check_scheduled.py
```

## License

Internal use - TVS Automobile Solutions

## Support

For issues or questions, contact the SCM Admin Team.
