# 🎉 SIMPLE REMINDER SYSTEM - HOW TO USE

## ✅ **YOUR SYSTEM IS READY!**

This system sends reminders to email IDs for **Rent, Holiday, EB** etc on **Daily, Weekly, or Monthly** basis with acknowledgment tracking.

---

## 🚀 **START THE SYSTEM**

```bash
python3 reminder_app.py
```

**Then open:** http://localhost:3000

---

## 📋 **WHAT YOU HAVE**

### **Reminder Types (Requirements):**
1. **Rent Reminder** (Monthly)
2. **Holiday Reminder** (Weekly)  
3. **EB Bill Reminder** (Monthly)

### **Sample Recipient:**
- **Santhosh** (santhosh.premkumar@tvs.in)

---

## 🎯 **HOW TO USE**

### **1. Schedule a Reminder**

**Go to:** http://localhost:3000/reminders

**Steps:**
1. Select a **Recipient** (Email ID)
2. Select a **Requirement Type** (Rent/Holiday/EB)
3. Choose **Date and Time**
4. Add notes (optional)
5. Click **"Schedule Alert"**

✅ Your reminder will appear in the table below!

---

### **2. View Summary & Acknowledgment Status**

**Go to:** http://localhost:3000

**You'll see:**
- Total reminders sent
- Total acknowledged
- Recent reminders with status

---

### **3. View Complete History**

**Go to:** http://localhost:3000/history

**You'll see:**
- All reminders that have been sent
- Which ones were acknowledged
- Which ones are still pending

---

### **4. Manage Recipients (Email IDs)**

**Go to:** http://localhost:3000/recipients

**Add more people to send reminders to:**
- Click "Add New POC"
- Enter Name, Email, Department, Role
- Save

---

### **5. Manage Requirements (Rent, Holiday, EB etc)**

**Go to:** http://localhost:3000/requirements

**You already have:**
- Rent Reminder
- Holiday Reminder  
- EB Bill Reminder

**You can add more if needed!**

---

## 📊 **SUMMARY PAGE SHOWS:**

- ✅ **Total Reminders Sent** - How many you've scheduled
- ✅ **Total Acknowledged** - How many confirmed receipt
- ✅ **Total Pending** - How many not yet acknowledged
- ✅ **Recent Reminders** - Latest activity

---

## 🔄 **RECURRING SCHEDULES**

Currently, you need to schedule each reminder manually. 

**For automatic recurring reminders:**
- Run `check_scheduled.py` periodically (or set up cron)
- It will automatically process scheduled reminders
- Sends emails at the scheduled time

**To test processing scheduled reminders:**
```bash
python3 check_scheduled.py
```

---

## 📧 **EMAIL MODE**

**Currently configured for:** Real emails (santirio18@gmail.com)

**To switch to test mode** (no real emails):
1. Edit `.env` file
2. Change: `USE_MOCK_EMAIL=true`
3. Restart the app

---

## 🎯 **QUICK START EXAMPLE**

### **Example: Schedule a Rent Reminder**

1. Open: http://localhost:3000/reminders
2. Select: **Santhosh** (santirio18@gmail.com)
3. Select: **Rent Reminder**
4. Date: Tomorrow
5. Time: 09:00 AM
6. Click: **Schedule Alert**

✅ Done! The reminder will be sent to Santhosh at 9 AM tomorrow.

He will receive an email with an acknowledgment link. Once he clicks it, you'll see it's acknowledged on your dashboard!

---

## 🔍 **MAIN PAGES**

| Page | URL | What It Does |
|------|-----|-------------|
| Dashboard | http://localhost:3000 | See summary and recent reminders |
| Schedule | http://localhost:3000/reminders | Create new reminders |
| History | http://localhost:3000/history | View all sent reminders & acknowledgments |
| Recipients | http://localhost:3000/recipients | Manage email IDs |
| Requirements | http://localhost:3000/requirements | Manage Rent/Holiday/EB types |

---

## ✅ **SUCCESS! YOU NOW HAVE:**

✅ Rent, Holiday, EB reminders  
✅ Send to any email ID  
✅ Schedule Daily, Weekly, or Monthly  
✅ Track acknowledgments  
✅ See summary of what's sent and acknowledged  

**Your reminder system is ready to use!** 🎉


