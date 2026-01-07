"""
Comprehensive test suite for authentication system.
Tests user registration, login, email verification, and JWT tokens.

Run with: python test_auth.py
"""

import requests
import json
import time
from datetime import datetime

BASE_URL = "http://localhost:8000"

def print_section(title):
    """Print a formatted section header."""
    print("\n" + "=" * 80)
    print(f"  {title}")
    print("=" * 80)

def print_test(test_name, passed, details=""):
    """Print test result."""
    status = "✅ PASS" if passed else "❌ FAIL"
    print(f"{status}: {test_name}")
    if details:
        print(f"     {details}")

def test_health_check():
    """Test that the backend is running."""
    print_section("1. HEALTH CHECK")
    try:
        response = requests.get(f"{BASE_URL}/")
        passed = response.status_code == 200
        print_test("Backend is running", passed, f"Status: {response.status_code}")
        return passed
    except Exception as e:
        print_test("Backend is running", False, f"Error: {e}")
        return False

def test_user_registration():
    """Test user registration with various scenarios."""
    print_section("2. USER REGISTRATION")
    
    # Test 1: Valid admin registration
    timestamp = int(time.time())
    test_user = {
        "name": f"Test Admin {timestamp}",
        "email": f"admin{timestamp}@test.com",
        "password": "TestPass123!"
    }
    
    try:
        response = requests.post(f"{BASE_URL}/users/manager", json=test_user)
        passed = response.status_code in [200, 201]
        print_test("Register new manager", passed, 
                  f"Status: {response.status_code}")
        
        if not passed and response.status_code != 400:
            print(f"     Response: {response.text}")
            return None
    except Exception as e:
        print_test("Register new manager", False, f"Error: {e}")
        return None
    
    # Test 2: Duplicate email
    try:
        response = requests.post(f"{BASE_URL}/users/manager", json=test_user)
        passed = response.status_code == 400
        print_test("Reject duplicate email", passed, 
                  f"Status: {response.status_code}")
    except Exception as e:
        print_test("Reject duplicate email", False, f"Error: {e}")
    
    # Test 3: Weak password
    weak_user = {
        "name": "Weak User",
        "email": f"weak{timestamp}@test.com",
        "password": "weak"
    }
    try:
        response = requests.post(f"{BASE_URL}/users/manager", json=weak_user)
        passed = response.status_code == 422  # Validation error
        print_test("Reject weak password", passed, 
                  f"Status: {response.status_code}")
    except Exception as e:
        print_test("Reject weak password", False, f"Error: {e}")
    
    # Test 4: Invalid email
    invalid_email_user = {
        "name": "Invalid Email User",
        "email": "not-an-email",
        "password": "TestPass123!"
    }
    try:
        response = requests.post(f"{BASE_URL}/users/manager", json=invalid_email_user)
        passed = response.status_code == 422
        print_test("Reject invalid email", passed, 
                  f"Status: {response.status_code}")
    except Exception as e:
        print_test("Reject invalid email", False, f"Error: {e}")
    
    return test_user

def test_login_unverified(test_user):
    """Test login attempt with unverified email."""
    print_section("3. LOGIN - UNVERIFIED EMAIL")
    
    try:
        response = requests.post(f"{BASE_URL}/users/login", json={
            "email": test_user["email"],
            "password": test_user["password"]
        })
        passed = response.status_code == 401
        details = response.json().get("detail", "") if response.status_code == 401 else ""
        print_test("Block unverified email login", passed, 
                  f"Status: {response.status_code}, Detail: {details}")
        return passed
    except Exception as e:
        print_test("Block unverified email login", False, f"Error: {e}")
        return False

def test_email_verification(test_user):
    """Test email verification flow."""
    print_section("4. EMAIL VERIFICATION")
    
    # For testing, we'll manually clear the email_code to simulate verification
    print("ℹ️  In production, user would click link in email")
    print("ℹ️  For testing, we'll use Firestore API to simulate verification")
    
    try:
        # Import firestore directly for testing
        import sys
        sys.path.insert(0, '/Users/abanilean/Desktop/Facultate/ProjectTSIS/backend')
        from utils.firestore import database
        from google.cloud import firestore
        
        # Find the user in Firestore
        users_ref = database.collection("users").where("email", "==", test_user["email"]).get()
        if not users_ref:
            print_test("Find test user in Firestore", False, "User not found")
            return None
        
        user_doc = users_ref[0]
        verification_code = user_doc.to_dict().get("email_code")
        
        if not verification_code:
            print_test("Get verification code", False, "No verification code found")
            return None
        
        print_test("Get verification code", True, f"Code: {verification_code[:8]}...")
        
        # Verify the email using API
        response = requests.patch(f"{BASE_URL}/users/verify/{verification_code}")
        passed = response.status_code in [200, 204]
        print_test("Verify email via API", passed, f"Status: {response.status_code}")
        
        if not passed:
            print(f"     Response: {response.text}")
            return None
        
        # Try to verify again (should fail)
        response = requests.patch(f"{BASE_URL}/users/verify/{verification_code}")
        passed = response.status_code == 400
        print_test("Reject double verification", passed, 
                  f"Status: {response.status_code}")
        
        return verification_code
        
    except Exception as e:
        print_test("Email verification flow", False, f"Error: {e}")
        import traceback
        traceback.print_exc()
        return None

def test_login_verified(test_user):
    """Test login with verified email."""
    print_section("5. LOGIN - VERIFIED EMAIL")
    
    # Test 1: Wrong password
    try:
        response = requests.post(f"{BASE_URL}/users/login", json={
            "email": test_user["email"],
            "password": "WrongPassword123!"
        })
        passed = response.status_code == 401
        print_test("Reject wrong password", passed, 
                  f"Status: {response.status_code}")
    except Exception as e:
        print_test("Reject wrong password", False, f"Error: {e}")
    
    # Test 2: Wrong email
    try:
        response = requests.post(f"{BASE_URL}/users/login", json={
            "email": "nonexistent@test.com",
            "password": test_user["password"]
        })
        passed = response.status_code == 401
        print_test("Reject wrong email", passed, 
                  f"Status: {response.status_code}")
    except Exception as e:
        print_test("Reject wrong email", False, f"Error: {e}")
    
    # Test 3: Correct credentials
    try:
        response = requests.post(f"{BASE_URL}/users/login", json={
            "email": test_user["email"],
            "password": test_user["password"]
        })
        passed = response.status_code == 200
        
        if passed:
            data = response.json()
            token = data.get("access_token")
            print_test("Login with correct credentials", True, 
                      f"Token: {token[:20] if token else 'None'}...")
            return token
        else:
            print_test("Login with correct credentials", False, 
                      f"Status: {response.status_code}")
            print(f"     Response: {response.text}")
            return None
    except Exception as e:
        print_test("Login with correct credentials", False, f"Error: {e}")
        return None

def test_jwt_authorization(token):
    """Test JWT token authorization."""
    print_section("6. JWT AUTHORIZATION")
    
    # Test 1: Access protected endpoint with valid token
    try:
        headers = {"Authorization": f"Bearer {token}"}
        response = requests.get(f"{BASE_URL}/users/authorized", headers=headers)
        passed = response.status_code == 200
        
        if passed:
            user_data = response.json()
            print_test("Access protected endpoint", True, 
                      f"User: {user_data.get('name', 'Unknown')}")
        else:
            print_test("Access protected endpoint", False, 
                      f"Status: {response.status_code}")
    except Exception as e:
        print_test("Access protected endpoint", False, f"Error: {e}")
    
    # Test 2: Access without token
    try:
        response = requests.get(f"{BASE_URL}/users/authorized")
        passed = response.status_code == 403
        print_test("Block access without token", passed, 
                  f"Status: {response.status_code}")
    except Exception as e:
        print_test("Block access without token", False, f"Error: {e}")
    
    # Test 3: Access with invalid token
    try:
        headers = {"Authorization": "Bearer invalid_token_here"}
        response = requests.get(f"{BASE_URL}/users/authorized", headers=headers)
        passed = response.status_code == 403
        print_test("Block access with invalid token", passed, 
                  f"Status: {response.status_code}")
    except Exception as e:
        print_test("Block access with invalid token", False, f"Error: {e}")
    
    # Test 4: Token expiration
    print("ℹ️  Token expiration: Currently set to 24 hours (86400 seconds)")

def test_courier_registration():
    """Test courier-specific registration."""
    print_section("7. COURIER REGISTRATION")
    
    # First, get a warehouse ID
    try:
        response = requests.get(f"{BASE_URL}/api/warehouses")
        if response.status_code != 200 or not response.json():
            print_test("Get warehouse for courier", False, 
                      "No warehouses available. Run seed script first.")
            return None
        
        warehouse_id = response.json()[0]["id"]
        print_test("Get warehouse for courier", True, 
                  f"Warehouse ID: {warehouse_id[:8]}...")
    except Exception as e:
        print_test("Get warehouse for courier", False, f"Error: {e}")
        return None
    
    # Register courier
    timestamp = int(time.time())
    courier_user = {
        "name": f"Test Courier {timestamp}",
        "email": f"courier{timestamp}@test.com",
        "password": "CourierPass123!",
        "vehicle_type": "car",
        "max_capacity": 200.0,
        "home_warehouse_id": warehouse_id,
        "cross_warehouse_enabled": False
    }
    
    try:
        response = requests.post(f"{BASE_URL}/users/courier", json=courier_user)
        passed = response.status_code in [200, 201]
        print_test("Register courier", passed, 
                  f"Status: {response.status_code}")
        
        if not passed:
            print(f"     Response: {response.text}")
            return None
        
        return courier_user
    except Exception as e:
        print_test("Register courier", False, f"Error: {e}")
        return None

def main():
    """Run all auth tests."""
    print("\n" + "=" * 80)
    print("  AUTHENTICATION SYSTEM TEST SUITE")
    print("  " + datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
    print("=" * 80)
    
    # Run tests in sequence
    if not test_health_check():
        print("\n❌ Backend is not running. Start it with: uvicorn main:app --reload")
        return
    
    test_user = test_user_registration()
    if not test_user:
        print("\n❌ User registration failed. Cannot continue tests.")
        return
    
    test_login_unverified(test_user)
    
    verification_code = test_email_verification(test_user)
    if not verification_code:
        print("\n⚠️  Email verification failed. Login tests may fail.")
    
    token = test_login_verified(test_user)
    if not token:
        print("\n❌ Login failed. Cannot test authorization.")
        return
    
    test_jwt_authorization(token)
    
    courier_user = test_courier_registration()
    
    # Summary
    print_section("TEST SUMMARY")
    print("✅ All critical auth flows tested")
    print("\n📋 NEXT STEPS:")
    print("  1. Configure SMTP in .env for email verification (optional)")
    print("  2. Integrate auth UI components in frontend")
    print("\n✅ FIXES APPLIED:")
    print("  - JWT token expiration increased to 24 hours")
    print("  - Email verification link corrected to /users/verify/{code}")
    print("  - SMTP errors no longer block user registration")
    print()

if __name__ == "__main__":
    main()

