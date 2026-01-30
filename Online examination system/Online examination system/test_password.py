#!/usr/bin/env python3
"""
Test script for password management functionality
"""

from database import db
import sys

def test_password_functions():
    """Test password hashing, validation, and update functions"""
    print("Testing password management functionality...")

    # Test password validation
    print("\n1. Testing password validation:")
    test_cases = [
        ("weak", False, "Too short"),
        ("weakpassword", False, "No uppercase/special chars"),
        ("Weakpassword", False, "No special chars"),
        ("Weakpassword1", False, "No special chars"),
        ("Weakpassword1!", True, "Valid password")
    ]

    for password, expected, desc in test_cases:
        result, msg = db.validate_password_strength(password)
        status = "✓" if result == expected else "✗"
        print(f"  {status} '{password}': {desc} - {msg}")

    # Test password hashing
    print("\n2. Testing password hashing:")
    password = "TestPassword123!"
    hashed = db.hash_password(password)
    verified = db.verify_password(password, hashed)
    print(f"  ✓ Password hashing: {'PASS' if verified else 'FAIL'}")

    # Test user registration and login
    print("\n3. Testing user registration and login:")
    test_email = "test@example.com"
    test_password = "TestPassword123!"

    # Register user
    success, msg = db.register_user("Test User", test_email, test_password)
    print(f"  ✓ Registration: {msg}")

    if success:
        # Login
        user = db.login_user(test_email, test_password)
        print(f"  ✓ Login: {'PASS' if user else 'FAIL'}")

        if user:
            # Test password update
            print("\n4. Testing password update:")
            new_password = "NewPassword123!"
            success, msg = db.update_password(user["_id"], test_password, new_password)
            print(f"  ✓ Password update: {msg}")

            if success:
                # Try old password (should fail)
                old_login = db.login_user(test_email, test_password)
                print(f"  ✓ Old password rejected: {'PASS' if not old_login else 'FAIL'}")

                # Try new password (should work)
                new_login = db.login_user(test_email, new_password)
                print(f"  ✓ New password accepted: {'PASS' if new_login else 'FAIL'}")

    # Test forgot password
    print("\n5. Testing forgot password:")
    success, msg = db.initiate_password_reset(test_email)
    print(f"  ✓ Password reset initiation: {msg}")

    # Clean up test user
    if success:
        db.users.delete_one({"Email": test_email})
        print("  ✓ Test user cleaned up")

    print("\nAll tests completed!")

if __name__ == "__main__":
    test_password_functions()