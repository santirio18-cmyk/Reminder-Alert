# Quick Start Guide

## 1. Install Dependencies

```bash
pip install -r requirements.txt
```

## 2. Initialize Sample Data

```bash
python setup.py
```

This creates:
- 3 sample POCs
- 2 sample checklists with items
- Sample assignments

## 3. Start the API Server

```bash
python app.py
```

The API will be available at `http://localhost:5000`

## 4. Test the API

### Get all POCs
```bash
curl http://localhost:5000/api/pocs
```

### Get all checklists
```bash
curl http://localhost:5000/api/checklists
```

### Get checklists for a specific POC
```bash
curl http://localhost:5000/api/pocs/1/checklists
```

### Trigger alerts manually
```bash
curl -X POST http://localhost:5000/api/alerts/trigger
```

This will send test emails (mock mode by default, so no actual emails sent).

## 5. Create Your Own Data

### Create a new POC
```bash
curl -X POST http://localhost:5000/api/pocs \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Your Name",
    "email": "your.email@example.com",
    "department": "Your Department",
    "role": "Your Role"
  }'
```

### Create a new checklist
```bash
curl -X POST http://localhost:5000/api/checklists \
  -H "Content-Type: application/json" \
  -d '{
    "title": "My Monthly Checklist",
    "description": "Description of what needs to be checked",
    "checklist_type": "CUSTOM",
    "frequency": "MONTHLY"
  }'
```

### Add items to the checklist
```bash
curl -X POST http://localhost:5000/api/checklists/1/items \
  -H "Content-Type: application/json" \
  -d '{
    "item": "Task 1",
    "description": "Description of task",
    "mandatory": true
  }'
```

### Assign checklist to POC
```bash
curl -X POST http://localhost:5000/api/assign \
  -H "Content-Type: application/json" \
  -d '{
    "poc_id": 1,
    "checklist_id": 1
  }'
```

## 6. Send Real Emails (Optional)

1. Edit `.env` or set environment variables:
```bash
export SENDER_EMAIL="your.email@gmail.com"
export SENDER_PASSWORD="your-app-specific-password"
export USE_MOCK_EMAIL="false"
```

For Gmail, you'll need to create an "App Password" in your Google Account settings.

2. Restart the server:
```bash
python app.py
```

3. Trigger alerts:
```bash
curl -X POST http://localhost:5000/api/alerts/trigger
```

## Next Steps

- Set up the scheduler for automatic monthly alerts
- Integrate with your existing systems via the API
- Customize email templates in `email_service.py`
- Add more checklists and POCs as needed


