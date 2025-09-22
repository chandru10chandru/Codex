#!/usr/bin/env python3
"""
Integration test script for Codex application
Tests the complete flow from frontend to backend
"""

import requests
import time
import json
import sys
from pathlib import Path

# Configuration
BACKEND_URL = "http://localhost:8000"
FRONTEND_URL = "http://localhost:3000"

def test_backend_health():
    """Test if backend is running"""
    try:
        response = requests.get(f"{BACKEND_URL}/health", timeout=5)
        if response.status_code == 200:
            print("✅ Backend is running")
            return True
        else:
            print(f"❌ Backend health check failed: {response.status_code}")
            return False
    except requests.exceptions.RequestException as e:
        print(f"❌ Backend is not accessible: {e}")
        return False

def test_frontend_health():
    """Test if frontend is running"""
    try:
        response = requests.get(FRONTEND_URL, timeout=5)
        if response.status_code == 200:
            print("✅ Frontend is running")
            return True
        else:
            print(f"❌ Frontend health check failed: {response.status_code}")
            return False
    except requests.exceptions.RequestException as e:
        print(f"❌ Frontend is not accessible: {e}")
        return False

def test_api_endpoints():
    """Test API endpoints"""
    endpoints = [
        ("/", "GET"),
        ("/health", "GET"),
        ("/auth/signup", "POST"),
        ("/auth/login", "POST"),
        ("/upload/zip", "POST"),
        ("/upload/github", "POST"),
        ("/query/", "POST"),
    ]
    
    print("\n🔍 Testing API endpoints...")
    
    for endpoint, method in endpoints:
        try:
            if method == "GET":
                response = requests.get(f"{BACKEND_URL}{endpoint}", timeout=5)
            else:
                # For POST endpoints, just check if they exist (don't send data)
                response = requests.post(f"{BACKEND_URL}{endpoint}", timeout=5)
            
            if response.status_code in [200, 401, 422, 405]:  # Valid responses
                print(f"✅ {method} {endpoint} - {response.status_code}")
            else:
                print(f"⚠️  {method} {endpoint} - {response.status_code}")
        except requests.exceptions.RequestException as e:
            print(f"❌ {method} {endpoint} - Error: {e}")

def test_authentication_flow():
    """Test complete authentication flow"""
    print("\n🔐 Testing authentication flow...")
    
    # Test signup
    signup_data = {
        "email": f"test_{int(time.time())}@example.com",
        "password": "testpassword123",
        "full_name": "Test User"
    }
    
    try:
        response = requests.post(f"{BACKEND_URL}/auth/signup", json=signup_data, timeout=10)
        if response.status_code == 200:
            print("✅ User signup successful")
            user_data = response.json()
        else:
            print(f"❌ User signup failed: {response.status_code} - {response.text}")
            return False
    except requests.exceptions.RequestException as e:
        print(f"❌ Signup request failed: {e}")
        return False
    
    # Test login
    login_data = {
        "email": signup_data["email"],
        "password": signup_data["password"]
    }
    
    try:
        response = requests.post(f"{BACKEND_URL}/auth/login", json=login_data, timeout=10)
        if response.status_code == 200:
            print("✅ User login successful")
            auth_data = response.json()
            token = auth_data["access_token"]
        else:
            print(f"❌ User login failed: {response.status_code} - {response.text}")
            return False
    except requests.exceptions.RequestException as e:
        print(f"❌ Login request failed: {e}")
        return False
    
    # Test protected endpoint
    headers = {"Authorization": f"Bearer {token}"}
    try:
        response = requests.get(f"{BACKEND_URL}/auth/me", headers=headers, timeout=10)
        if response.status_code == 200:
            print("✅ Protected endpoint access successful")
            return True
        else:
            print(f"❌ Protected endpoint access failed: {response.status_code}")
            return False
    except requests.exceptions.RequestException as e:
        print(f"❌ Protected endpoint request failed: {e}")
        return False

def test_query_suggestions():
    """Test query suggestions endpoint"""
    print("\n💡 Testing query suggestions...")
    
    try:
        response = requests.get(f"{BACKEND_URL}/query/suggestions", timeout=10)
        if response.status_code == 200:
            data = response.json()
            if "suggestions" in data:
                print(f"✅ Query suggestions retrieved: {len(data['suggestions'])} suggestions")
                return True
            else:
                print("❌ Query suggestions format invalid")
                return False
        else:
            print(f"❌ Query suggestions failed: {response.status_code}")
            return False
    except requests.exceptions.RequestException as e:
        print(f"❌ Query suggestions request failed: {e}")
        return False

def main():
    """Run all integration tests"""
    print("🧪 Codex Integration Test Suite")
    print("=" * 50)
    
    # Test backend health
    if not test_backend_health():
        print("\n❌ Backend is not running. Please start the backend first:")
        print("   cd backend && python start.py")
        sys.exit(1)
    
    # Test frontend health
    if not test_frontend_health():
        print("\n⚠️  Frontend is not running. Please start the frontend:")
        print("   cd frontend && npm run dev")
        print("   (This is optional for API testing)")
    
    # Test API endpoints
    test_api_endpoints()
    
    # Test authentication flow
    if not test_authentication_flow():
        print("\n❌ Authentication flow failed")
        sys.exit(1)
    
    # Test query suggestions
    if not test_query_suggestions():
        print("\n⚠️  Query suggestions test failed")
    
    print("\n🎉 Integration tests completed!")
    print("\n📋 Next steps:")
    print("1. Start the frontend: cd frontend && npm run dev")
    print("2. Open http://localhost:3000 in your browser")
    print("3. Create an account and start using Codex!")
    print("\n📚 For more information, see INTEGRATION_GUIDE.md")

if __name__ == "__main__":
    main()
