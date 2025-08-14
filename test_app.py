#!/usr/bin/env python3
"""
Simple Test Script for Laisur Todo App
This script tests basic functionality to catch any obvious bugs.
"""

import requests
import json
import time

def test_app():
    """Test the basic functionality of the todo app"""
    base_url = "http://localhost:5000"
    
    print("🧪 Testing Laisur Todo App...")
    print("=" * 50)
    
    # Test 1: Check if app is running
    try:
        response = requests.get(f"{base_url}/")
        print(f"✅ App is running (Status: {response.status_code})")
    except requests.exceptions.ConnectionError:
        print("❌ App is not running. Please start the app first with: python todo.py")
        return False
    
    # Test 2: Test signup
    try:
        test_user = f"testuser_{int(time.time())}"
        signup_data = {
            'username': test_user,
            'password': 'testpass123'
        }
        response = requests.post(f"{base_url}/signup", data=signup_data)
        if response.status_code == 200:
            print(f"✅ Signup successful for user: {test_user}")
        else:
            print(f"❌ Signup failed (Status: {response.status_code})")
            return False
    except Exception as e:
        print(f"❌ Signup test failed: {str(e)}")
        return False
    
    # Test 3: Test login
    try:
        login_data = {
            'username': test_user,
            'password': 'testpass123'
        }
        response = requests.post(f"{base_url}/", data=login_data, allow_redirects=False)
        if response.status_code == 302:  # Redirect after successful login
            print("✅ Login successful")
        else:
            print(f"❌ Login failed (Status: {response.status_code})")
            return False
    except Exception as e:
        print(f"❌ Login test failed: {str(e)}")
        return False
    
    # Test 4: Test home page access (should redirect to login if not authenticated)
    try:
        response = requests.get(f"{base_url}/home", allow_redirects=False)
        if response.status_code == 302:  # Redirect to login
            print("✅ Home page properly redirects unauthenticated users")
        else:
            print(f"⚠️  Home page access (Status: {response.status_code})")
    except Exception as e:
        print(f"❌ Home page test failed: {str(e)}")
    
    print("\n🎉 Basic tests completed successfully!")
    print("💡 To test the full functionality:")
    print("   1. Start the app: python todo.py")
    print("   2. Open http://localhost:5000 in your browser")
    print("   3. Sign up with a new account")
    print("   4. Test creating, editing, and deleting tasks")
    
    return True

if __name__ == "__main__":
    test_app() 