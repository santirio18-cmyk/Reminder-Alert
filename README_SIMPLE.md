# 🎯 SIMPLE REMINDER SYSTEM

Send reminders to email IDs for **Rent, Holiday, EB** etc with **Daily, Weekly, or Monthly** scheduling and acknowledgment tracking.

---

## ✅ **SYSTEM IS READY!**

Your reminder system is working perfectly with:
- ✅ Rent Reminder (Monthly)
- ✅ Holiday Reminder (Weekly)
- ✅ EB Bill Reminder (Monthly)
- ✅ Email recipient: Santhosh (santhosh.premkumar@tvs.in)
- ✅ Acknowledgment tracking
- ✅ Summary dashboard

---

## 🚀 **HOW TO RUN**

### **Start the Application:**

```bash
python3 reminder_app.py
```

Then open: **http://localhost:3000**

---

## 📋 **MAIN FEATURES**

### **1. Schedule Reminders** 
**URL:** http://localhost:3000/reminders

Select:
- **Recipient** (Email ID)
- **Requirement** (Rent/Holiday/EB)
- **Date & Time**
- Submit

✅ Reminder will be sent at scheduled time!

### **2. View Summary & Acknowledgments**
**URL:** http://localhost:3000

See:
- Total reminders sent
- Total acknowledged
- Total pending
- Recent reminders with status

### **3. View History**
**URL:** http://localhost:3000/history

See all:
- Sent reminders
- Acknowledgments received
- Pending acknowledgments

### **4. Manage Recipients**
**URL:** http://localhost:3000/recipients

Add/remove people to send reminders to

### **5. Manage Requirements**
**URL:** http://localhost:3000/requirements

Add/remove reminder types (Rent, Holiday, EB, etc)

---

## 🎯 **QUICK EXAMPLE**

**Schedule a Rent Reminder:**

1. Go to: http://localhost:3000/reminders
2. Select: **Santhosh** (santhosh.premkumar@tvs.in)
3. Select: **Rent Reminder**
4. Choose: Tomorrow, 09:00 AM
5. Click: **Schedule Alert**

✅ Done! Email will be sent tomorrow at 9 AM.

---

## 📊 **WHAT IT DOES**

1. **Schedules** reminders for specific date/time
2. **Sends** email to recipient automatically
3. **Tracks** if email was sent successfully
4. **Receives** acknowledgment when recipient clicks link
5. **Shows** summary of sent and acknowledged reminders

---

## 🔧 **SETUP**

Already configured:
- Database: SQLite (alerts.db)
- Email: Real mode (santirio18@gmail.com)
- Recipients: Santhosh added
- Requirements: Rent, Holiday, EB added

**To add more recipients or requirements:**
Use the web interface at the URLs above!

---

## 📅 **RECURRING SCHEDULES**

To process scheduled reminders automatically:

```bash
python3 check_scheduled.py
```

This runs all reminders that are due and sends the emails.

**For automatic processing:**
- Set up cron job to run `check_scheduled.py` every hour
- Or schedule it to run daily/weekly as needed

---

## 📧 **EMAIL MODE**

**Currently:** Real Emails (santirio18@gmail.com)

**To test without sending real emails:**
1. Edit `.env` file
2. Change: `USE_MOCK_EMAIL=true`
3. Restart app

---

## 📁 **KEY FILES**

- `reminder_app.py` - Main application
- `database.py` - Database operations
- `email_service.py` - Email sending
- `scheduler.py` - Alert processing
- `check_scheduled.py` - Process scheduled reminders
- `setup_reminders.py` - Initial setup

---

## 🎉 **SUCCESS!**

Your reminder system is ready to use:
- ✅ Schedule Rent, Holiday, EB reminders
- ✅ Send to any email ID
- ✅ Track acknowledgments
- ✅ View summaries

**Start using it now!** 🚀

---

## 📖 **DETAILED GUIDE**

See `HOW_TO_USE.md` for complete step-by-step instructions.


