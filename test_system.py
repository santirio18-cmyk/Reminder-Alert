#!/usr/bin/env python3
"""
Quick test script to verify the Alerts System is working
"""

import requests
import time
import subprocess
import sys
from datetime import datetime, timedelta

def test_system():
    """Test the entire system"""
    print("🧪 TESTING ALERTS SYSTEM")
    print("=" * 40)
    
    # Test 1: Check if web app is running
    print("1. Testing web app connection...")
    try:
        response = requests.get('http://localhost:3000', timeout=5)
        if response.status_code == 200:
            print("   ✅ Web app is running")
        else:
            print(f"   ❌ Web app returned status {response.status_code}")
            return False
    except Exception as e:
        print(f"   ❌ Web app not accessible: {e}")
        return False
    
    # Test 2: Check schedule page
    print("2. Testing schedule page...")
    try:
        response = requests.get('http://localhost:3000/schedule', timeout=5)
        if response.status_code == 200:
            print("   ✅ Schedule page accessible")
            
            # Check if form elements are present
            content = response.text
            if 'select.*poc_id' in content.lower() and 'select.*checklist_id' in content.lower():
                print("   ✅ Schedule form elements present")
            else:
                print("   ❌ Schedule form elements missing")
                return False
        else:
            print(f"   ❌ Schedule page returned status {response.status_code}")
            return False
    except Exception as e:
        print(f"   ❌ Schedule page error: {e}")
        return False
    
    # Test 3: Test scheduling functionality
    print("3. Testing schedule creation...")
    try:
        future_time = datetime.now() + timedelta(minutes=5)
        form_data = {
            'poc_id': '4',
            'checklist_id': '1',
            'scheduled_date': future_time.strftime('%Y-%m-%d'),
            'scheduled_time': future_time.strftime('%H:%M'),
            'notes': 'System Test'
        }
        
        response = requests.post('http://localhost:3000/schedule', data=form_data, timeout=10)
        if response.status_code in [200, 302]:
            print("   ✅ Schedule creation successful")
        else:
            print(f"   ❌ Schedule creation failed: {response.status_code}")
            return False
    except Exception as e:
        print(f"   ❌ Schedule creation error: {e}")
        return False
    
    # Test 4: Check if schedule appears in UI
    print("4. Testing schedule display...")
    try:
        response = requests.get('http://localhost:3000/schedule', timeout=5)
        if 'System Test' in response.text:
            print("   ✅ Schedule appears in UI")
        else:
            print("   ❌ Schedule not visible in UI")
            return False
    except Exception as e:
        print(f"   ❌ Schedule display error: {e}")
        return False
    
    print("\n🎉 ALL TESTS PASSED!")
    print("✅ Your Alerts System is working perfectly!")
    print("\n🌐 Access your system:")
    print("   Main: http://localhost:3000")
    print("   Schedule: http://localhost:3000/schedule")
    print("   Summary: http://localhost:3000/summary")
    
    return True

def main():
    """Main function"""
    print("🔍 ALERTS SYSTEM - QUICK TEST")
    print("=" * 40)
    
    if test_system():
        print("\n✅ System is ready to use!")
    else:
        print("\n❌ System has issues. Please check the logs.")
        sys.exit(1)

if __name__ == "__main__":
    main()


