#!/bin/bash

echo "=== Email Configuration Setup ==="
echo ""
echo "To receive real emails, you need to configure SMTP settings."
echo ""

# Check if .env file exists
if [ ! -f .env ]; then
    echo "Creating .env file..."
    touch .env
fi

echo "Please provide your email configuration:"
echo ""

# Get email settings
read -p "Enter your email address: " sender_email
read -p "Enter your email password (or app password for Gmail): " sender_password
read -p "Enter SMTP server (default: smtp.gmail.com): " smtp_server
read -p "Enter SMTP port (default: 587): " smtp_port

# Set defaults
smtp_server=${smtp_server:-smtp.gmail.com}
smtp_port=${smtp_port:-587}

# Write to .env file
cat > .env << EOF
# Email Configuration
SENDER_EMAIL=$sender_email
SENDER_PASSWORD=$sender_password
SMTP_SERVER=$smtp_server
SMTP_PORT=$smtp_port
USE_MOCK_EMAIL=false

# API Configuration
PORT=8080
EOF

echo ""
echo "Configuration saved to .env file!"
echo ""
echo "For Gmail users:"
echo "1. Enable 2-factor authentication"
echo "2. Generate an 'App Password' in your Google Account settings"
echo "3. Use the app password instead of your regular password"
echo ""
echo "To apply these settings, restart the web application:"
echo "1. Stop the current web app (Ctrl+C)"
echo "2. Run: python3 web_app.py"
echo ""
echo "Then test by sending alerts again!"


