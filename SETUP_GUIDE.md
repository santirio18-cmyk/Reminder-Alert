# Complete Setup Guide for Reminder System

This guide explains how anyone can download, set up, and run the Reminder System on their own computer.

---

## 📋 Table of Contents

1. [Prerequisites](#prerequisites)
2. [Step 1: Clone the Repository](#step-1-clone-the-repository)
3. [Step 2: Install Dependencies](#step-2-install-dependencies)
4. [Step 3: Set Up Environment Variables](#step-3-set-up-environment-variables)
5. [Step 4: Initialize the Database](#step-4-initialize-the-database)
6. [Step 5: Run the Application](#step-5-run-the-application)
7. [Troubleshooting](#troubleshooting)

---

## Prerequisites

Before starting, make sure you have:

- **Python 3.7 or higher** installed
  - Check: Open terminal and type `python3 --version`
  - Download: https://www.python.org/downloads/
- **Git** installed (usually comes with macOS/Windows)
  - Check: Type `git --version` in terminal
  - Download: https://git-scm.com/downloads
- **A GitHub account** (optional, only if you want to clone)

---

## Step 1: Clone the Repository

### What is "Cloning"?

**Cloning** means downloading a copy of the entire project from GitHub to your computer. Think of it like downloading a folder with all the code files.

### How to Clone:

#### Option A: Using Command Line (Terminal)

1. **Open Terminal** (macOS) or Command Prompt/PowerShell (Windows)

2. **Navigate to where you want to save the project:**
   ```bash
   cd ~/Desktop
   # Or any folder you prefer
   ```

3. **Clone the repository:**
   ```bash
   git clone https://github.com/santirio18-cmyk/Reminder-Alert.git
   ```

4. **Enter the project folder:**
   ```bash
   cd Reminder-Alert
   ```

#### Option B: Using GitHub Desktop (Easier for Beginners)

1. **Download GitHub Desktop**: https://desktop.github.com/
2. **Install and sign in** to your GitHub account
3. **Click "File" → "Clone Repository"**
4. **Go to URL tab** and paste:
   ```
   https://github.com/santirio18-cmyk/Reminder-Alert.git
   ```
5. **Choose a location** and click "Clone"

#### Option C: Download as ZIP

1. Go to: https://github.com/santirio18-cmyk/Reminder-Alert
2. Click the green **"Code"** button
3. Select **"Download ZIP"**
4. Extract the ZIP file to your desired location

---

## Step 2: Install Dependencies

### What are "Dependencies"?

**Dependencies** are external Python libraries/packages that the application needs to run. The `requirements.txt` file lists all of them.

### How to Install:

1. **Open Terminal** in the project folder:
   ```bash
   cd Reminder-Alert
   ```

2. **Create a virtual environment** (recommended, keeps packages isolated):
   ```bash
   python3 -m venv venv
   ```

3. **Activate the virtual environment:**
   
   **On macOS/Linux:**
   ```bash
   source venv/bin/activate
   ```
   
   **On Windows:**
   ```bash
   venv\Scripts\activate
   ```
   
   You'll see `(venv)` appear in your terminal prompt.

4. **Install all dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

   This command reads `requirements.txt` and installs:
   - Flask (web framework)
   - python-dotenv (for .env files)
   - And other required packages

5. **Wait for installation** to complete. You should see:
   ```
   Successfully installed flask-2.x.x python-dotenv-x.x.x ...
   ```

---

## Step 3: Set Up Environment Variables

### What is the .env File?

The **.env file** contains your email configuration (sender email, password, etc.). It's like a secret configuration file that shouldn't be shared publicly.

### Why Do We Need It?

- The `.env` file is **NOT included** in the GitHub repository (for security)
- Each person needs to create their own `.env` file with their email credentials
- This keeps your email password safe and private

### How to Create Your .env File:

1. **In the project folder**, look for `.env.example` file
   - This is a template showing what's needed

2. **Create a new file** named `.env` (note the dot at the beginning):
   
   **On macOS/Linux:**
   ```bash
   cp .env.example .env
   ```
   
   **Or manually create:**
   - Create a new file called `.env` in the project root
   - Copy the content from `.env.example`

3. **Open `.env` file** in a text editor and fill in your details:

   ```bash
   # Email Configuration
   SENDER_EMAIL=your_email@gmail.com
   SENDER_PASSWORD=your_app_password_here
   SMTP_SERVER=smtp.gmail.com
   SMTP_PORT=587
   USE_MOCK_EMAIL=false
   ```

4. **Replace the placeholder values:**
   - `SENDER_EMAIL`: Your Gmail address (or other email)
   - `SENDER_PASSWORD`: Your email password or app password
   - Other values usually work as-is for Gmail

### Setting Up Gmail (Important!):

Gmail requires an **App Password** instead of your regular password:

1. **Enable 2-Step Verification**:
   - Go to: https://myaccount.google.com/security
   - Turn on "2-Step Verification"

2. **Generate App Password**:
   - Go to: https://myaccount.google.com/apppasswords
   - Select "Mail" and "Other (Custom name)"
   - Name it "Reminder System"
   - Copy the 16-character password

3. **Use the App Password** in `.env`:
   ```bash
   SENDER_PASSWORD=abcd efgh ijkl mnop
   # Remove spaces: abcdefghijklmnop
   ```

### Example .env File:

```bash
SENDER_EMAIL=john.doe@gmail.com
SENDER_PASSWORD=abcdefghijklmnop
SMTP_SERVER=smtp.gmail.com
SMTP_PORT=587
USE_MOCK_EMAIL=false
```

**⚠️ Never share your `.env` file! It contains sensitive information.**

---

## Step 4: Initialize the Database

The application needs a database to store reminders, recipients, and history.

1. **Run the setup script:**
   ```bash
   python3 setup_reminders.py
   ```

2. **This will create:**
   - Database file (`alerts.db`)
   - Default reminder types (Rent, Holiday, EB)
   - Sample recipient (optional)

3. **You should see:**
   ```
   ✅ Created Rent Reminder (ID: 1)
   ✅ Created Holiday Reminder (ID: 2)
   ✅ Created EB Bill Reminder (ID: 3)
   🎉 SIMPLE REMINDER SYSTEM READY!
   ```

---

## Step 5: Run the Application

Now you're ready to start the Reminder System!

1. **Make sure you're in the project folder:**
   ```bash
   cd Reminder-Alert
   ```

2. **Activate virtual environment** (if you created one):
   ```bash
   source venv/bin/activate  # macOS/Linux
   # OR
   venv\Scripts\activate     # Windows
   ```

3. **Start the application:**
   ```bash
   python3 simple_scheduler.py
   ```

4. **You should see:**
   ```
   🔔 Background scheduler started - checking every minute
    * Running on http://127.0.0.1:3000
    * Press CTRL+C to quit
   ```

5. **Open your web browser** and go to:
   ```
   http://localhost:3000
   ```

6. **You should see the Reminder System dashboard!**

---

## Complete Step-by-Step Summary

Here's the complete process in one place:

```bash
# 1. Clone the repository
git clone https://github.com/santirio18-cmyk/Reminder-Alert.git
cd Reminder-Alert

# 2. Create virtual environment (optional but recommended)
python3 -m venv venv
source venv/bin/activate  # macOS/Linux
# OR
venv\Scripts\activate     # Windows

# 3. Install dependencies
pip install -r requirements.txt

# 4. Create .env file
cp .env.example .env
# Then edit .env with your email credentials

# 5. Initialize database
python3 setup_reminders.py

# 6. Run the application
python3 simple_scheduler.py

# 7. Open browser to http://localhost:3000
```

---

## Troubleshooting

### "python3: command not found"
- Use `python` instead of `python3`
- Or install Python from https://www.python.org/

### "git: command not found"
- Install Git from https://git-scm.com/downloads

### "pip: command not found"
- Try `python3 -m pip` instead
- Or install pip: `python3 -m ensurepip --upgrade`

### "Email not sending"
- Check `.env` file has correct credentials
- For Gmail, make sure you're using App Password
- Verify `USE_MOCK_EMAIL=false`

### "Port 3000 already in use"
- Another application is using port 3000
- Stop other applications or change port in `simple_scheduler.py`

### "Module not found" errors
- Make sure you ran `pip install -r requirements.txt`
- Activate virtual environment if you created one

---

## What Others Will See

When someone clones your repository, they get:

✅ **All the code** - Complete application
✅ **README.md** - Documentation
✅ **requirements.txt** - List of dependencies
✅ **.env.example** - Template for configuration
✅ **setup_reminders.py** - Database initialization script

❌ **NOT included:**
- Your `.env` file (their email config)
- Your database files (their data)
- Your personal data

This means:
- Everyone gets the same code
- Each person configures it with their own email
- Each person has their own database

---

## Security Notes

1. **Never commit `.env` file** - It's in `.gitignore` for a reason
2. **Use App Passwords** - Never use your regular email password
3. **Keep `.env` private** - Don't share it with anyone
4. **Regular passwords** - If someone has access to your computer, they can see `.env`

---

## Next Steps After Setup

1. **Add Recipients** - Add email addresses to send reminders to
2. **Schedule Reminders** - Set up your first reminder
3. **Test Email** - Schedule a test reminder to verify emails work
4. **Bulk Upload** - Use CSV to schedule multiple reminders

---

## Summary

**Cloning** = Download the code from GitHub  
**Dependencies** = Install required Python packages  
**.env file** = Configure your email settings (private, not on GitHub)  
**Database** = Initialize with default data  
**Run** = Start the application and use it!

Each person who clones the repository gets their own copy and needs to:
1. Install dependencies (one-time)
2. Create their own `.env` file (one-time)
3. Run the application (every time they want to use it)

This way, everyone has the same code but their own configuration!

