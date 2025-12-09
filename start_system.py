#!/usr/bin/env python3
"""
Reliable startup script for the Alerts System
This script handles port conflicts and ensures the system starts properly
"""

import os
import sys
import subprocess
import time
import signal
from pathlib import Path

def kill_process_on_port(port):
    """Kill any process using the specified port"""
    try:
        result = subprocess.run(['lsof', '-ti', f':{port}'], 
                              capture_output=True, text=True)
        if result.stdout.strip():
            pids = result.stdout.strip().split('\n')
            for pid in pids:
                if pid:
                    print(f"Killing process {pid} on port {port}")
                    os.kill(int(pid), signal.SIGTERM)
                    time.sleep(1)
    except Exception as e:
        print(f"Error killing processes on port {port}: {e}")

def start_web_app():
    """Start the web application"""
    print("🚀 Starting Alerts System...")
    
    # Kill any existing processes on port 3000
    kill_process_on_port(3000)
    time.sleep(2)
    
    # Start the web app
    try:
        print("📱 Starting web application on http://localhost:3000")
        print("📊 Dashboard: http://localhost:3000/summary")
        print("📅 Schedule: http://localhost:3000/schedule")
        print("👥 POCs: http://localhost:3000/pocs")
        print("📋 Checklists: http://localhost:3000/checklists")
        print("🔗 Assignments: http://localhost:3000/assign")
        print()
        print("Press Ctrl+C to stop the server")
        print("=" * 50)
        
        # Start the web app
        subprocess.run([sys.executable, 'web_app.py'])
        
    except KeyboardInterrupt:
        print("\n🛑 Server stopped by user")
    except Exception as e:
        print(f"❌ Error starting web app: {e}")
        return False
    
    return True

def main():
    """Main function"""
    print("=" * 50)
    print("🎯 ALERTS SYSTEM - RELIABLE STARTUP")
    print("=" * 50)
    
    # Check if we're in the right directory
    if not Path('web_app.py').exists():
        print("❌ Error: web_app.py not found. Please run this script from the Alerts System directory.")
        sys.exit(1)
    
    # Start the system
    start_web_app()

if __name__ == "__main__":
    main()


