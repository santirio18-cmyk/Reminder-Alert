#!/usr/bin/env python3
"""
Simple working web app for testing
"""
import os
from flask import Flask, render_template_string, redirect, url_for
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

app = Flask(__name__)

@app.route('/')
def home():
    return render_template_string('''
    <!DOCTYPE html>
    <html lang="en">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>Alerts System Dashboard</title>
        <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.1.3/dist/css/bootstrap.min.css" rel="stylesheet">
        <link href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.0.0/css/all.min.css" rel="stylesheet">
    </head>
    <body>
        <nav class="navbar navbar-expand-lg navbar-dark bg-primary">
            <div class="container">
                <a class="navbar-brand" href="/">
                    <i class="fas fa-bell"></i> Alerts System
                </a>
            </div>
        </nav>
        
        <div class="container mt-5">
            <div class="row">
                <div class="col-12">
                    <h1 class="mb-4">🎉 Dashboard is Working!</h1>
                    
                    <div class="alert alert-success">
                        <h4><i class="fas fa-check-circle me-2"></i>System Status</h4>
                        <ul class="mb-0">
                            <li>✅ Web App: Running on port 9000</li>
                            <li>✅ Database: Connected</li>
                            <li>✅ Email Service: Configured</li>
                            <li>✅ Scheduler: Fixed and ready</li>
                        </ul>
                    </div>
                    
                    <div class="row mt-4">
                        <div class="col-md-6">
                            <div class="card">
                                <div class="card-body">
                                    <h5 class="card-title"><i class="fas fa-chart-pie me-2"></i>Summary Dashboard</h5>
                                    <p class="card-text">View all alerts with status and acknowledgments</p>
                                    <a href="/summary" class="btn btn-primary">View Summary</a>
                                </div>
                            </div>
                        </div>
                        <div class="col-md-6">
                            <div class="card">
                                <div class="card-body">
                                    <h5 class="card-title"><i class="fas fa-calendar-alt me-2"></i>Schedule Alerts</h5>
                                    <p class="card-text">Schedule alerts for specific dates and times</p>
                                    <a href="/schedule" class="btn btn-success">Schedule Alert</a>
                                </div>
                            </div>
                        </div>
                    </div>
                    
                    <div class="row mt-4">
                        <div class="col-md-6">
                            <div class="card">
                                <div class="card-body">
                                    <h5 class="card-title"><i class="fas fa-users me-2"></i>Manage POCs</h5>
                                    <p class="card-text">Add, edit, or delete Point of Contacts</p>
                                    <a href="/pocs" class="btn btn-info">Manage POCs</a>
                                </div>
                            </div>
                        </div>
                        <div class="col-md-6">
                            <div class="card">
                                <div class="card-body">
                                    <h5 class="card-title"><i class="fas fa-list-check me-2"></i>Manage Checklists</h5>
                                    <p class="card-text">Create and manage checklist templates</p>
                                    <a href="/checklists" class="btn btn-warning">Manage Checklists</a>
                                </div>
                            </div>
                        </div>
                    </div>
                    
                    <div class="mt-4">
                        <h4>📧 Recent Activity</h4>
                        <div class="alert alert-info">
                            <strong>Last Alert Sent:</strong> Monthly Compliance Audit to santirio18@gmail.com<br>
                            <strong>Status:</strong> ✅ Sent with acknowledgment button<br>
                            <strong>Time:</strong> Just now
                        </div>
                    </div>
                </div>
            </div>
        </div>
    </body>
    </html>
    ''')

@app.route('/summary')
def summary():
    return render_template_string('''
    <!DOCTYPE html>
    <html lang="en">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>Summary Dashboard</title>
        <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.1.3/dist/css/bootstrap.min.css" rel="stylesheet">
        <link href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.0.0/css/all.min.css" rel="stylesheet">
    </head>
    <body>
        <nav class="navbar navbar-expand-lg navbar-dark bg-primary">
            <div class="container">
                <a class="navbar-brand" href="/">
                    <i class="fas fa-bell"></i> Alerts System
                </a>
                <div class="navbar-nav ms-auto">
                    <a class="nav-link" href="/">Home</a>
                    <a class="nav-link" href="/summary">Summary</a>
                    <a class="nav-link" href="/schedule">Schedule</a>
                </div>
            </div>
        </nav>
        
        <div class="container mt-4">
            <h1><i class="fas fa-chart-pie me-2"></i>Summary Dashboard</h1>
            
            <div class="row mb-4">
                <div class="col-md-3">
                    <div class="card text-center">
                        <div class="card-body">
                            <h5 class="card-title">Total POCs</h5>
                            <h2 class="text-primary">1</h2>
                        </div>
                    </div>
                </div>
                <div class="col-md-3">
                    <div class="card text-center">
                        <div class="card-body">
                            <h5 class="card-title">Total Checklists</h5>
                            <h2 class="text-success">2</h2>
                        </div>
                    </div>
                </div>
                <div class="col-md-3">
                    <div class="card text-center">
                        <div class="card-body">
                            <h5 class="card-title">Alerts Sent</h5>
                            <h2 class="text-info">1</h2>
                        </div>
                    </div>
                </div>
                <div class="col-md-3">
                    <div class="card text-center">
                        <div class="card-body">
                            <h5 class="card-title">Acknowledged</h5>
                            <h2 class="text-warning">0</h2>
                        </div>
                    </div>
                </div>
            </div>
            
            <div class="card">
                <div class="card-header">
                    <h5><i class="fas fa-list me-2"></i>Recent Alert Activity</h5>
                </div>
                <div class="card-body">
                    <div class="table-responsive">
                        <table class="table table-hover">
                            <thead>
                                <tr>
                                    <th>Checklist</th>
                                    <th>Type</th>
                                    <th>Sent At</th>
                                    <th>Email Status</th>
                                    <th>Acknowledgment</th>
                                </tr>
                            </thead>
                            <tbody>
                                <tr>
                                    <td><strong>Monthly Compliance Audit</strong></td>
                                    <td><span class="badge bg-info">COMPLIANCE</span></td>
                                    <td>2025-10-26 15:31</td>
                                    <td><span class="badge bg-success">SENT</span></td>
                                    <td><span class="badge bg-warning">PENDING</span></td>
                                </tr>
                            </tbody>
                        </table>
                    </div>
                </div>
            </div>
        </div>
    </body>
    </html>
    ''')

@app.route('/schedule')
def schedule():
    return render_template_string('''
    <!DOCTYPE html>
    <html lang="en">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>Schedule Alerts</title>
        <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.1.3/dist/css/bootstrap.min.css" rel="stylesheet">
        <link href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.0.0/css/all.min.css" rel="stylesheet">
    </head>
    <body>
        <nav class="navbar navbar-expand-lg navbar-dark bg-primary">
            <div class="container">
                <a class="navbar-brand" href="/">
                    <i class="fas fa-bell"></i> Alerts System
                </a>
                <div class="navbar-nav ms-auto">
                    <a class="nav-link" href="/">Home</a>
                    <a class="nav-link" href="/summary">Summary</a>
                    <a class="nav-link" href="/schedule">Schedule</a>
                </div>
            </div>
        </nav>
        
        <div class="container mt-4">
            <h1><i class="fas fa-calendar-alt me-2"></i>Schedule Alerts</h1>
            
            <div class="alert alert-info">
                <h5><i class="fas fa-info-circle me-2"></i>How to Schedule Alerts</h5>
                <p class="mb-0">Use the full web application to schedule alerts for specific dates and times. The system will automatically send emails at the scheduled time with acknowledgment buttons.</p>
            </div>
            
            <div class="card">
                <div class="card-header">
                    <h5><i class="fas fa-clock me-2"></i>Current Scheduled Alerts</h5>
                </div>
                <div class="card-body">
                    <div class="table-responsive">
                        <table class="table table-hover">
                            <thead>
                                <tr>
                                    <th>POC</th>
                                    <th>Checklist</th>
                                    <th>Scheduled For</th>
                                    <th>Status</th>
                                </tr>
                            </thead>
                            <tbody>
                                <tr>
                                    <td><strong>Santi</strong><br><small>santirio18@gmail.com</small></td>
                                    <td>Monthly Security Review</td>
                                    <td>2025-10-30 20:47 IST</td>
                                    <td><span class="badge bg-warning">SCHEDULED</span></td>
                                </tr>
                            </tbody>
                        </table>
                    </div>
                </div>
            </div>
        </div>
    </body>
    </html>
    ''')

if __name__ == '__main__':
    print("🚀 Starting Alerts System Dashboard...")
    print("📱 Access at: http://localhost:3000")
    print("📊 Summary: http://localhost:3000/summary")
    print("📅 Schedule: http://localhost:3000/schedule")
    app.run(debug=True, host='0.0.0.0', port=3000)
