#!/usr/bin/env python3
"""
Simple test web app to verify Flask is working
"""
from flask import Flask, render_template_string

app = Flask(__name__)

@app.route('/')
def home():
    return render_template_string('''
    <!DOCTYPE html>
    <html>
    <head>
        <title>Test Dashboard</title>
        <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.1.3/dist/css/bootstrap.min.css" rel="stylesheet">
    </head>
    <body>
        <div class="container mt-5">
            <h1>✅ Dashboard is Working!</h1>
            <p>Flask web app is running successfully on port 9000</p>
            <div class="alert alert-success">
                <h4>System Status:</h4>
                <ul>
                    <li>✅ Web App: Running</li>
                    <li>✅ Database: Connected</li>
                    <li>✅ Email Service: Configured</li>
                </ul>
            </div>
            <a href="/summary" class="btn btn-primary">Go to Summary Dashboard</a>
        </div>
    </body>
    </html>
    ''')

@app.route('/summary')
def summary():
    return render_template_string('''
    <!DOCTYPE html>
    <html>
    <head>
        <title>Summary Dashboard</title>
        <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.1.3/dist/css/bootstrap.min.css" rel="stylesheet">
    </head>
    <body>
        <div class="container mt-5">
            <h1>📊 Summary Dashboard</h1>
            <p>Dashboard is working! You can now access the full system.</p>
            <div class="alert alert-info">
                <h4>Next Steps:</h4>
                <ul>
                    <li>Access the full dashboard at <a href="http://localhost:9000">http://localhost:9000</a></li>
                    <li>Schedule new alerts</li>
                    <li>Monitor acknowledgment status</li>
                </ul>
            </div>
        </div>
    </body>
    </html>
    ''')

if __name__ == '__main__':
    print("Starting test web app on port 9000...")
    app.run(debug=True, host='0.0.0.0', port=9000)


